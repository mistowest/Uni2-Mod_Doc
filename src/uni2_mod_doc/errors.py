"""Shared exception hierarchy for uni2-mod-doc."""


class Uni2ModDocError(Exception):
    """Base class for expected, user-facing tool errors."""


class ArchiveError(Uni2ModDocError):
    """Base class for data archive index errors."""


class NotAnIndexError(ArchiveError):
    """The file does not satisfy the data archive index header rules."""


class ArchiveIntegrityError(ArchiveError):
    """The file looks like an index but is internally inconsistent."""


class ArchiveExtractionError(ArchiveError):
    """An archive entry could not be extracted safely."""


class PatError(Uni2ModDocError):
    """Base class for PAniDataFile (.pat) errors."""


class PatExtractionError(PatError):
    """A DDS atlas could not be extracted safely."""


class RegistryError(Uni2ModDocError):
    """The resource-format registry is invalid."""


class DocsCheckError(Uni2ModDocError):
    """A repository documentation check failed."""


class DocsToolError(Uni2ModDocError):
    """A documentation listing, search or read request was invalid."""
