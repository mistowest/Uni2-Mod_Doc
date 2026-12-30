from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from uni2_mod_doc import __version__, mcp
from tests.fixtures import FixtureEntry, build_pat_bytes, write_archive_fixture

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"

EXPECTED_TOOLS = {
    "archive_scan",
    "archive_index_info",
    "archive_list_folders",
    "archive_list_entries",
    "archive_extract_path",
    "pat_inspect",
    "pat_validate",
    "pat_extract_dds",
    "registry_list",
    "registry_get",
    "registry_validate",
    "docs_list",
    "docs_search",
    "docs_read",
    "docs_check",
}


def _subprocess_env(
    overrides: dict[str, str] | None = None,
    remove: tuple[str, ...] = (),
) -> dict[str, str]:
    env = os.environ.copy()
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(SRC_DIR) + ((os.pathsep + existing) if existing else "")
    for key in remove:
        env.pop(key, None)
    if overrides:
        env.update(overrides)
    return env


def run_mcp(
    messages: list[Any],
    *,
    root: Path = REPO_ROOT,
    timeout: int = 60,
    env_overrides: dict[str, str] | None = None,
    remove_env: tuple[str, ...] = (),
) -> tuple[list[dict[str, Any]], subprocess.CompletedProcess[str]]:
    lines = [
        message if isinstance(message, str) else json.dumps(message, ensure_ascii=False)
        for message in messages
    ]
    payload = "\n".join(lines) + ("\n" if lines else "")
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "uni2_mod_doc",
            "mcp",
            "serve",
            "--root",
            str(root),
        ],
        input=payload,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=REPO_ROOT,
        env=_subprocess_env(env_overrides, remove_env),
        timeout=timeout,
    )
    responses: list[dict[str, Any]] = []
    for line in proc.stdout.splitlines():
        if line.strip():
            responses.append(json.loads(line))
    return responses, proc


def initialize_message(request_id: int, version: str = "2025-06-18") -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "method": "initialize",
        "params": {
            "protocolVersion": version,
            "capabilities": {},
            "clientInfo": {"name": "uni2-test", "version": "1"},
        },
    }


class McpScript:
    """Build a batch of JSON-RPC messages and inspect responses by id."""

    def __init__(
        self,
        *,
        root: Path = REPO_ROOT,
        env_overrides: dict[str, str] | None = None,
        remove_env: tuple[str, ...] = (),
    ) -> None:
        self.root = root
        self.env_overrides = env_overrides
        self.remove_env = remove_env
        self.messages: list[Any] = []
        self._next_id = 1
        self.responses: list[dict[str, Any]] = []
        self.by_id: dict[Any, dict[str, Any]] = {}
        self.proc: subprocess.CompletedProcess[str] | None = None

    def request(self, method: str, params: Any | None = None) -> int:
        request_id = self._next_id
        self._next_id += 1
        message: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method,
        }
        if params is not None:
            message["params"] = params
        self.messages.append(message)
        return request_id

    def notify(self, method: str, params: Any | None = None) -> None:
        message: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            message["params"] = params
        self.messages.append(message)

    def call(self, tool: str, arguments: dict[str, Any] | None = None) -> int:
        params: dict[str, Any] = {"name": tool}
        if arguments is not None:
            params["arguments"] = arguments
        return self.request("tools/call", params)

    def run(self) -> "McpScript":
        self.responses, self.proc = run_mcp(
            self.messages,
            root=self.root,
            env_overrides=self.env_overrides,
            remove_env=self.remove_env,
        )
        self.by_id = {
            response.get("id"): response
            for response in self.responses
            if "id" in response
        }
        return self

    def result(self, request_id: int) -> dict[str, Any]:
        response = self.by_id[request_id]
        if "error" in response:
            self.fail(f"unexpected protocol error for id {request_id}: {response}")
        return response["result"]

    def error(self, request_id: int) -> dict[str, Any]:
        response = self.by_id[request_id]
        if "error" not in response:
            self.fail(f"expected protocol error for id {request_id}: {response}")
        return response["error"]

    def payload(self, request_id: int) -> dict[str, Any]:
        result = self.result(request_id)
        self.assert_tool_success(result)
        return json.loads(result["content"][0]["text"])

    def tool_error(self, request_id: int) -> str:
        result = self.result(request_id)
        self.assert_tool_error(result)
        return result["content"][0]["text"]

    @staticmethod
    def assert_tool_success(result: dict[str, Any]) -> None:
        if result.get("isError") is not False:
            raise AssertionError(f"tool call failed: {result}")

    @staticmethod
    def assert_tool_error(result: dict[str, Any]) -> None:
        if result.get("isError") is not True:
            raise AssertionError(f"expected tool error: {result}")

    @staticmethod
    def fail(message: str) -> None:
        raise AssertionError(message)


class McpProtocolTests(unittest.TestCase):
    def test_protocol_handshake_listings_and_errors(self) -> None:
        script = McpScript(root=REPO_ROOT)
        init_id = script.request("initialize", initialize_message(0)["params"])
        script.notify("notifications/initialized")
        script.notify("notifications/unknown-notification")
        ping_id = script.request("ping")
        tools_id = script.request("tools/list")
        resources_id = script.request("resources/list")
        templates_id = script.request("resources/templates/list")
        unknown_method_id = script.request("does/not/exist")
        unknown_tool_id = script.call("no_such_tool", {})
        invalid_arg_type_id = script.call("docs_search", {"query": 123})
        invalid_bool_as_int_id = script.call("archive_list_folders", {"index_file": "x", "limit": True})
        unknown_arg_id = script.call("docs_list", {"bogus": 1})
        missing_arg_id = script.request("tools/call", {"name": "docs_search", "arguments": {}})
        out_of_range_id = script.call("pat_inspect", {"file": "x.pat", "max_items": 501})
        missing_uri_id = script.request("resources/read", {})
        unsupported_protocol_id = script.request(
            "initialize", initialize_message(0, version="1999-01-01")["params"]
        )
        script.messages.append("{this is not valid json")
        script.run()
        assert script.proc is not None

        self.assertEqual(script.proc.returncode, 0, script.proc.stderr)
        self.assertEqual(script.proc.stderr, "")
        # 14 requests + 1 malformed line; two notifications produce no response.
        self.assertEqual(len(script.responses), 15)

        init = script.result(init_id)
        self.assertEqual(init["protocolVersion"], "2025-06-18")
        self.assertEqual(init["serverInfo"]["name"], "uni2-mod-doc")
        self.assertEqual(init["serverInfo"]["version"], __version__)
        self.assertIn("tools", init["capabilities"])
        self.assertIn("resources", init["capabilities"])
        self.assertIn("Read-only", init["instructions"])

        fallback = script.result(unsupported_protocol_id)
        self.assertEqual(fallback["protocolVersion"], "2025-06-18")
        self.assertEqual(script.result(ping_id), {})

        tools = script.result(tools_id)["tools"]
        tool_map = {tool["name"]: tool for tool in tools}
        self.assertEqual(set(tool_map), EXPECTED_TOOLS)
        for name, tool in tool_map.items():
            self.assertTrue(tool["description"], name)
            self.assertEqual(tool["inputSchema"]["type"], "object", name)
            self.assertFalse(tool["inputSchema"]["additionalProperties"], name)
            self.assertIn("readOnlyHint", tool["annotations"], name)
        self.assertTrue(tool_map["archive_scan"]["annotations"]["readOnlyHint"])
        self.assertTrue(tool_map["pat_inspect"]["annotations"]["readOnlyHint"])
        self.assertFalse(tool_map["archive_extract_path"]["annotations"]["readOnlyHint"])
        self.assertFalse(tool_map["pat_extract_dds"]["annotations"]["readOnlyHint"])

        resources = script.result(resources_id)["resources"]
        uris = {resource["uri"] for resource in resources}
        self.assertIn("uni2://docs/README.md", uris)
        self.assertIn("uni2://docs/mcp/README.md", uris)
        self.assertIn("uni2://docs/pt-BR/README.md", uris)
        self.assertIn("uni2://docs/es/README.md", uris)
        self.assertIn("uni2://skills/uni2-pat-inspection/SKILL.md", uris)
        self.assertIn("uni2://skills/uni2-pat-inspection/SKILL.pt-BR.md", uris)
        self.assertIn("uni2://skills/uni2-pat-inspection/SKILL.es.md", uris)
        for resource in resources:
            self.assertEqual(resource["mimeType"], "text/markdown")
            self.assertTrue(resource["name"].endswith(".md"))
        self.assertEqual(script.result(templates_id), {"resourceTemplates": []})

        self.assertEqual(script.error(unknown_method_id)["code"], -32601)
        self.assertEqual(script.error(unknown_tool_id)["code"], -32602)
        self.assertEqual(script.error(invalid_arg_type_id)["code"], -32602)
        self.assertEqual(script.error(invalid_bool_as_int_id)["code"], -32602)
        self.assertEqual(script.error(unknown_arg_id)["code"], -32602)
        self.assertEqual(script.error(missing_arg_id)["code"], -32602)
        self.assertEqual(script.error(out_of_range_id)["code"], -32602)
        self.assertEqual(script.error(missing_uri_id)["code"], -32602)

        parse_errors = [r for r in script.responses if r.get("id") is None]
        self.assertEqual(len(parse_errors), 1)
        self.assertEqual(parse_errors[0]["error"]["code"], -32700)

    def test_stdio_size_limit_and_clean_eof(self) -> None:
        oversized = json.dumps(
            {"jsonrpc": "2.0", "id": 1, "method": "ping", "params": {"pad": "x" * 100}}
        )
        allowed = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"})
        limit = len(allowed.encode("utf-8"))
        payload = f"{oversized}\n{allowed}\n".encode("utf-8")
        out = io.BytesIO()
        with mock.patch.object(mcp, "MAX_MESSAGE_BYTES", limit):
            rc = mcp.serve_stdio(
                REPO_ROOT, instream=io.BytesIO(payload), outstream=out
            )
        self.assertEqual(rc, 0)
        responses = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual(len(responses), 2)
        self.assertEqual(responses[0]["id"], None)
        self.assertEqual(responses[0]["error"]["code"], -32600)
        self.assertEqual(responses[0]["error"]["message"], "Message too large")
        self.assertEqual(responses[1], {"jsonrpc": "2.0", "id": 2, "result": {}})

    def test_resource_read_and_traversal_rejection(self) -> None:
        script = McpScript(root=REPO_ROOT)
        script.request("initialize", initialize_message(0)["params"])
        readme_id = script.request("resources/read", {"uri": "uni2://docs/README.md"})
        skill_id = script.request(
            "resources/read", {"uri": "uni2://skills/uni2-pat-inspection/SKILL.md"}
        )
        traversal_id = script.request("resources/read", {"uri": "uni2://docs/../README.md"})
        unknown_kind_id = script.request("resources/read", {"uri": "uni2://other/README.md"})
        missing_id = script.request("resources/read", {"uri": "uni2://docs/no-such-file.md"})
        non_markdown_id = script.request("resources/read", {"uri": "uni2://docs/../README.txt"})
        script.run()
        assert script.proc is not None
        self.assertEqual(script.proc.returncode, 0, script.proc.stderr)

        readme = script.result(readme_id)["contents"][0]
        self.assertEqual(readme["uri"], "uni2://docs/README.md")
        self.assertEqual(readme["mimeType"], "text/markdown")
        self.assertIn("# Uni2-Mod_Doc Documentation", readme["text"])

        skill = script.result(skill_id)["contents"][0]
        self.assertIn("name: uni2-pat-inspection", skill["text"])
        self.assertIn("pat_validate", skill["text"])

        for request_id in (traversal_id, unknown_kind_id, missing_id, non_markdown_id):
            self.assertEqual(script.error(request_id)["code"], -32002)

    def test_archive_tools_env_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            game_dir = tmp / "d"
            pat_bytes = build_pat_bytes()
            write_archive_fixture(
                game_dir,
                entries=[FixtureEntry("grpdat\\System", "demo.pat", pat_bytes)],
            )
            output = tmp / "from-env.pat"

            script = McpScript(
                root=REPO_ROOT, env_overrides={"UNI2_GAME_DIR": str(game_dir)}
            )
            script.request("initialize", initialize_message(0)["params"])
            scan_id = script.call("archive_scan", {"include_indexes": True})
            extract_id = script.call(
                "archive_extract_path",
                {
                    "virtual_path": "grpdat/System/demo.pat",
                    "output": str(output),
                },
            )
            script.run()
            assert script.proc is not None
            self.assertEqual(script.proc.returncode, 0, script.proc.stderr)
            self.assertEqual(script.proc.stderr, "")
            scan = script.payload(scan_id)
            self.assertTrue(scan["ok"])
            self.assertEqual(scan["entries"], 1)
            extracted = script.payload(extract_id)
            self.assertEqual(extracted["bytes_written"], len(pat_bytes))
            self.assertEqual(output.read_bytes(), pat_bytes)

            no_env = McpScript(root=REPO_ROOT, remove_env=("UNI2_GAME_DIR",))
            no_env.request("initialize", initialize_message(0)["params"])
            missing_id = no_env.call("archive_scan", {})
            no_env.run()
            assert no_env.proc is not None
            self.assertEqual(no_env.proc.returncode, 0, no_env.proc.stderr)
            self.assertIn("UNI2_GAME_DIR", no_env.tool_error(missing_id))

    def test_archive_and_pat_tools_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            game_dir = tmp / "d"
            work_dir = tmp / "work"
            work_dir.mkdir()
            pat_bytes = build_pat_bytes()
            write_archive_fixture(
                game_dir,
                entries=[
                    FixtureEntry("grpdat\\System", "demo.pat", pat_bytes),
                    FixtureEntry("data\\chr000", "chr000.ha6", b"data"),
                ],
            )
            bad_pat = tmp / "bad.pat"
            bad_pat.write_bytes(b"not a PAT file")

            script = McpScript(root=REPO_ROOT)
            script.request("initialize", initialize_message(0)["params"])
            scan_id = script.call(
                "archive_scan", {"d_dir": str(game_dir), "include_indexes": True}
            )
            info_id = script.call("archive_index_info", {"index_file": str(game_dir / "Idx0")})
            folders_page1_id = script.call(
                "archive_list_folders", {"index_file": str(game_dir / "Idx0"), "limit": 1}
            )
            folders_page2_id = script.call(
                "archive_list_folders",
                {"index_file": str(game_dir / "Idx0"), "offset": 1, "limit": 1},
            )
            entries_folder_id = script.call(
                "archive_list_entries",
                {
                    "index_file": str(game_dir / "Idx0"),
                    "folder": "grpdat/System",
                    "limit": 1,
                },
            )
            entries_all_id = script.call(
                "archive_list_entries",
                {"index_file": str(game_dir / "Idx0"), "limit": 1, "offset": 0},
            )
            extracted_path = work_dir / "demo.pat"
            extract_id = script.call(
                "archive_extract_path",
                {
                    "d_dir": str(game_dir),
                    "virtual_path": "grpdat/System/demo.pat",
                    "output": str(extracted_path),
                },
            )
            extract_again_id = script.call(
                "archive_extract_path",
                {
                    "d_dir": str(game_dir),
                    "virtual_path": "grpdat/System/demo.pat",
                    "output": str(extracted_path),
                },
            )
            extract_force_id = script.call(
                "archive_extract_path",
                {
                    "d_dir": str(game_dir),
                    "virtual_path": "grpdat/System/demo.pat",
                    "output": str(extracted_path),
                    "force": True,
                },
            )
            validate_id = script.call("pat_validate", {"file": str(extracted_path)})
            inspect_id = script.call(
                "pat_inspect",
                {"file": str(extracted_path), "include_details": True, "max_items": 1},
            )
            inspect_summary_id = script.call("pat_inspect", {"file": str(extracted_path)})
            dds_dir = work_dir / "dds"
            extract_dds_id = script.call(
                "pat_extract_dds", {"file": str(extracted_path), "output_dir": str(dds_dir)}
            )
            extract_dds_again_id = script.call(
                "pat_extract_dds", {"file": str(extracted_path), "output_dir": str(dds_dir)}
            )
            extract_dds_force_id = script.call(
                "pat_extract_dds",
                {"file": str(extracted_path), "output_dir": str(dds_dir), "force": True},
            )
            bad_validate_id = script.call("pat_validate", {"file": str(bad_pat)})
            bad_extract_id = script.call(
                "pat_extract_dds",
                {"file": str(bad_pat), "output_dir": str(work_dir / "bad-dds")},
            )
            script.run()
            assert script.proc is not None
            self.assertEqual(script.proc.returncode, 0, script.proc.stderr)
            self.assertEqual(script.proc.stderr, "")

            scan = script.payload(scan_id)
            self.assertTrue(scan["ok"])
            self.assertEqual(scan["indexes_found"], 1)
            self.assertEqual(scan["indexes_valid"], 1)
            self.assertEqual(scan["folders"], 2)
            self.assertEqual(scan["entries"], 2)
            self.assertEqual(scan["entry_sizes"], [80])
            self.assertEqual(scan["errors"], [])
            self.assertEqual(len(scan["indexes"]), 1)

            info = script.payload(info_id)
            self.assertTrue(info["valid"])
            self.assertEqual(info["archive"], "Arc0")
            self.assertEqual(info["entries"], 2)
            self.assertEqual(info["issues"], [])
            self.assertNotIn("entries_detail", info)

            folders1 = script.payload(folders_page1_id)
            self.assertEqual(folders1["total"], 2)
            self.assertEqual(len(folders1["folders"]), 1)
            self.assertTrue(folders1["truncated"])
            folders2 = script.payload(folders_page2_id)
            self.assertEqual(len(folders2["folders"]), 1)
            self.assertFalse(folders2["truncated"])

            entries_folder = script.payload(entries_folder_id)
            self.assertEqual(entries_folder["total"], 1)
            self.assertEqual(entries_folder["entries"][0]["name"], "demo.pat")
            self.assertFalse(entries_folder["truncated"])
            entries_all = script.payload(entries_all_id)
            self.assertEqual(entries_all["total"], 2)
            self.assertEqual(len(entries_all["entries"]), 1)
            self.assertTrue(entries_all["truncated"])

            extracted = script.payload(extract_id)
            expected_sha = hashlib.sha256(pat_bytes).hexdigest()
            self.assertEqual(extracted["bytes_written"], len(pat_bytes))
            self.assertEqual(extracted["sha256"], expected_sha)
            self.assertEqual(extracted_path.read_bytes(), pat_bytes)
            self.assertIn("already exists", script.tool_error(extract_again_id))
            self.assertEqual(script.payload(extract_force_id)["sha256"], expected_sha)

            validation = script.payload(validate_id)
            self.assertTrue(validation["ok"])
            self.assertEqual(
                validation["counts"],
                {"patterns": 1, "sprites": 1, "parts": 1, "atlases": 2, "atlases_with_dds": 2},
            )
            self.assertEqual(validation["issues"], [])

            inspect = script.payload(inspect_id)
            self.assertEqual(len(inspect["parts"]), 1)
            self.assertEqual(len(inspect["patterns"]), 1)
            self.assertEqual(inspect["details"]["parts_total"], 1)
            self.assertFalse(inspect["details"]["parts_truncated"])
            self.assertEqual(len(inspect["atlases"]), 2)
            summary = script.payload(inspect_summary_id)
            self.assertNotIn("parts", summary)
            self.assertNotIn("patterns", summary)
            self.assertNotIn("details", summary)

            dds_result = script.payload(extract_dds_id)
            self.assertGreaterEqual(len(dds_result["extracted"]), 1)
            self.assertEqual(len(dds_result["extracted"]), 2)
            self.assertTrue((dds_dir / "test.dds").is_file())
            self.assertTrue((dds_dir / "rle.dds").is_file())
            for item in dds_result["extracted"]:
                data = Path(item["output"]).read_bytes()
                self.assertEqual(len(data), item["bytes_written"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), item["sha256"])
                self.assertTrue(data.startswith(b"DDS "))
            self.assertIn("already exists", script.tool_error(extract_dds_again_id))
            self.assertTrue(script.payload(extract_dds_force_id)["ok"])

            bad_validation = script.payload(bad_validate_id)
            self.assertFalse(bad_validation["ok"])
            codes = {issue["code"] for issue in bad_validation["issues"]}
            self.assertIn("missing_signature", codes)
            self.assertIn("refusing to extract", script.tool_error(bad_extract_id))

    def test_registry_and_docs_tools(self) -> None:
        script = McpScript(root=REPO_ROOT)
        script.request("initialize", initialize_message(0)["params"])
        registry_list_id = script.call("registry_list", {})
        registry_get_id = script.call("registry_get", {"id": "panidatafile-pat"})
        registry_missing_id = script.call("registry_get", {"id": "no-such-format"})
        registry_validate_id = script.call("registry_validate", {})
        docs_list_id = script.call("docs_list", {"path_prefix": "docs/formats"})
        docs_search_id = script.call("docs_search", {"query": "AddonApi", "limit": 3})
        docs_search_native_id = script.call(
            "docs_search",
            {"query": "AddonApi", "path_prefix": "docs/improvement-mod", "limit": 20},
        )
        docs_search_miss_id = script.call("docs_search", {"query": "zzzz-no-such-term-zzzz"})
        docs_read_id = script.call("docs_read", {"path": "docs/README.md"})
        docs_read_truncated_id = script.call(
            "docs_read", {"path": "docs/README.md", "max_bytes": 512}
        )
        docs_read_traversal_id = script.call("docs_read", {"path": "../README.md"})
        docs_read_non_md_id = script.call("docs_read", {"path": "LICENSE"})
        docs_read_missing_id = script.call("docs_read", {"path": "docs/does-not-exist.md"})
        docs_check_id = script.call("docs_check", {})
        script.run()
        assert script.proc is not None
        self.assertEqual(script.proc.returncode, 0, script.proc.stderr)
        self.assertEqual(script.proc.stderr, "")

        listed = script.payload(registry_list_id)
        ids = {item["id"] for item in listed["formats"]}
        self.assertGreaterEqual(len(ids), 7)
        for expected in (
            "data-archive-index",
            "panidatafile-pat",
            "pat-rle-atlas",
            "dds",
            "ha6",
            "pal",
            "fbxex-stage-model",
        ):
            self.assertIn(expected, ids)

        got = script.payload(registry_get_id)
        self.assertEqual(got["entry"]["id"], "panidatafile-pat")
        self.assertEqual(got["metadata"]["id"], "panidatafile-pat")
        self.assertFalse(got["metadata"]["reconstruction_implied"])
        self.assertFalse(got["metadata"]["tooling"]["write"])
        self.assertFalse(got["metadata"]["tooling"]["reconstruct"])
        self.assertTrue(got["metadata"]["evidence"])
        self.assertTrue(got["metadata"]["limits"])
        self.assertIn("unknown format", script.tool_error(registry_missing_id))

        validated = script.payload(registry_validate_id)
        self.assertTrue(validated["ok"])
        self.assertEqual(validated["issues"], [])

        docs_files = script.payload(docs_list_id)
        self.assertGreaterEqual(docs_files["total"], 7)
        self.assertTrue(all(item["path"].startswith("docs/formats/") for item in docs_files["files"]))
        self.assertTrue(all(item["bytes"] > 0 for item in docs_files["files"]))

        search = script.payload(docs_search_id)
        self.assertGreater(len(search["matches"]), 0)
        self.assertLessEqual(len(search["matches"]), 3)
        self.assertGreaterEqual(search["total"], len(search["matches"]))
        for match in search["matches"]:
            self.assertTrue(match["path"].endswith(".md"))
            self.assertGreaterEqual(match["line"], 1)
            self.assertIn("addonapi", match["text"].lower())
        native_search = script.payload(docs_search_native_id)
        self.assertTrue(
            any(match["path"] == "docs/improvement-mod/native-api.md" for match in native_search["matches"])
        )
        self.assertTrue(
            all(match["path"].startswith("docs/improvement-mod/") for match in native_search["matches"])
        )
        miss = script.payload(docs_search_miss_id)
        self.assertEqual(miss["total"], 0)
        self.assertEqual(miss["matches"], [])
        self.assertFalse(miss["truncated"])

        readme = script.payload(docs_read_id)
        self.assertEqual(readme["path"], "docs/README.md")
        self.assertIn("# Uni2-Mod_Doc Documentation", readme["text"])
        self.assertFalse(readme["truncated"])
        self.assertEqual(readme["returned_bytes"], readme["file_bytes"])

        truncated = script.payload(docs_read_truncated_id)
        self.assertTrue(truncated["truncated"])
        self.assertEqual(truncated["returned_bytes"], 512)
        self.assertGreater(truncated["file_bytes"], 512)

        for request_id in (docs_read_traversal_id, docs_read_non_md_id, docs_read_missing_id):
            message = script.tool_error(request_id)
            self.assertTrue(message.startswith("error: "))

        check = script.payload(docs_check_id)
        self.assertTrue(check["ok"], check["issues"])
        self.assertEqual(check["issues"], [])


if __name__ == "__main__":
    unittest.main()
