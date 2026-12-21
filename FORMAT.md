# IMPRESSO — format specification / especificação do formato

**Specification 1.0 (proposed).** This describes the recommended generation profile, not a restriction enforced by the metadata-reader plugin.

## Português

IMPRESSO é um descritor bibliográfico para livros físicos. É um pacote EPUB 3 válido, com metadados e, quando disponível, capa. Contém apenas uma página informativa, não o texto da obra. O mesmo pacote pode usar as extensões `.impresso` (principal), `.physical`, `.print` ou `.printed`. Todas são equivalentes para leitura de metadados, mas o Calibre armazena cada uma como um formato distinto.

### Perfil de geração

- ZIP válido, com a entrada inicial `mimetype` sem compressão e com o conteúdo exato `application/epub+zip`.
- `META-INF/container.xml` aponta para o documento OPF.
- O OPF EPUB 3 possui manifesto, spine, documento de navegação e uma página XHTML curta, explicando que o livro é físico. Recursos locais, UTF-8, sem DRM, scripts, recursos externos ou texto integral da obra.
- Metadados mínimos: `dc:title`, `dc:identifier` (UUID estável do registro, referenciado pelo atributo `unique-identifier`), `dc:language` (BCP 47) e `dcterms:modified` (UTC).
- Quando conhecidos, incluir `dc:creator` (um por autor), `dc:publisher`, `dc:date` (publicação da edição catalogada), `dc:description`, `dc:subject` (uma tag por elemento), e ISBN verdadeiro da edição como `dc:identifier` adicional com prefixo `urn:isbn:`. Não inventar informações. A capa deve corresponder à edição ou ser explicitamente identificada como ilustrativa.
- Capa JPEG ou PNG incorporada, declarada no manifesto com `properties="cover-image"`. A capa é recomendada, não obrigatória.
- Nome sugerido: `Título - Autor.impresso`. Em outros idiomas o nome e metadados podem permanecer no idioma original.
- Não há esquema próprio para campos adicionais, tags particulares, banco de dados, API ou serviço obrigatórios.

O conteúdo pode ser validado como EPUB usando uma cópia temporária com extensão `.epub`. A extensão final é personalizada; o plugin reutiliza o leitor de metadados EPUB do Calibre, não um leitor de livros nem um escritor de metadados.

## English

IMPRESSO is an EPUB-based bibliographic descriptor for a physical book. It contains metadata and an optional cover, plus a short notice page instead of the actual book text. The primary suffix is `.impresso`; `.physical`, `.print`, and `.printed` are equivalent aliases. Calibre stores them as distinct formats.

### Recommended generation profile

- A valid EPUB 3 ZIP container; its first entry is an uncompressed `mimetype` file containing exactly `application/epub+zip`. `META-INF/container.xml` locates the OPF.
- The OPF has a manifest, spine and navigation document. Include a short XHTML notice that the resource represents a physical book. Use local UTF-8 resources, no full book text, DRM, scripts or external dependencies.
- Required: `dc:title`, stable record UUID as `dc:identifier` referenced by `unique-identifier`, BCP 47 `dc:language`, and UTC `dcterms:modified`.
- If known: separate `dc:creator` entries, `dc:publisher`, edition publication `dc:date`, `dc:description`, one `dc:subject` per tag, and the genuine edition ISBN as an additional `dc:identifier` (URN). Omit unknown facts. Use the actual edition cover or clearly label an illustrative cover.
- Embed JPEG or PNG artwork and mark it `properties="cover-image"` in the manifest. Cover is recommended, not required.
- Validate a temporary copy with the `.epub` suffix. The plugin only reads metadata; it does not implement a renderer, metadata writer, custom schema, or service.

## Reference / referência

[EPUB 3.3 — W3C Recommendation](https://www.w3.org/TR/epub-33/). See [examples](example-books/) for three metadata-only sample files.
