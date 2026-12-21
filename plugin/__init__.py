# SPDX-License-Identifier: GPL-3.0-or-later
# Assisted-by: Borges (ChatGPT)
"""Read bibliographic metadata and covers from EPUB-based physical-book records."""

from calibre.customize import MetadataReaderPlugin


class ImpressoMetadataReader(MetadataReaderPlugin):
    name = "Impresso Metadata Reader"
    description = "Read metadata from EPUB-based physical book records"
    author = "calibre-impresso contributors"
    version = (0, 2, 0)
    file_types = {"impresso", "physical", "print", "printed"}
    supported_platforms = ["linux", "osx", "windows"]

    def get_metadata(self, stream, type):
        from calibre.ebooks.metadata.epub import get_metadata

        stream.seek(0)
        return get_metadata(stream, ftype="epub")
