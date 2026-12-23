# Exemplos / Examples

These three EPUB-based descriptors exercise the three alternative extensions. They contain no literary text, no ISBN, no claimed physical edition or publisher, and no private collection data. The authors' original works are in the public domain in Brazil (Brazilian Copyright Law 9.610/1998, Article 41). The embedded typographic covers are original illustrative designs for these examples; they do not reproduce publisher artwork and are covered by the repository license. Titles, authors and broad subject tags are included; no specific edition is asserted.

| File | Work | Author |
|---|---|---|
| `memorias-postumas-de-bras-cubas.physical` | Memórias Póstumas de Brás Cubas | Machado de Assis |
| `o-cortico.print` | O Cortiço | Aluísio Azevedo |
| `triste-fim-de-policarpo-quaresma.printed` | Triste fim de Policarpo Quaresma | Lima Barreto |

References: [MEC Livros — Memórias Póstumas de Brás Cubas](https://meclivros.mec.gov.br/search/view-work?id=300000233), [Biblioteca Nacional — Machado de Assis via Domínio Público](https://dominiopublico.mec.gov.br/pesquisa/DetalheObraForm.do?co_obra=2038), [Biblioteca Nacional — Aluísio Azevedo](https://bndigital.bn.gov.br/aluisio-azevedo/), [Biblioteca Nacional — Lima Barreto](https://bndigital.bn.gov.br/dossies/periodicos-literatura/personagens-periodicos-literatura/lima-barreto/), [Brazilian copyright law](https://www.gov.br/aeb/pt-br/acesso-a-informacao/institucional/legislacao/L9610.pdf).

All three carry the tag `calibre-impresso-example`. Use a test library if possible; remove the sample records by their title and tag after testing. If the same books already exist, use a disposable library or avoid automatic merging. For native CWNG ingestion, configure the extensions in Extra File Extensions (CWNG v4.1.92 or later). To also test web upload, configure Allowed Upload Fileformats first; the UI may apply separate extension or content validation. Never disable the global content-validation setting just to admit a custom descriptor. If it fails, use the ingest folder and report the UI error. These packages are example descriptors, not actual ebooks or edition records.

Os arquivos não contêm o texto integral da obra nem reproduzem capas de editoras. A capa tipográfica é ilustrativa. O formato PHYSICAL foi importado pela interface web na v0.2.0. O mantenedor do CWNG também relatou um teste bem-sucedido com PHYSICAL no CWNG v4.1.92. O formato principal IMPRESSO foi validado no CWNG v4.1.93 com o plugin v0.3.0. A validação integrada das três extensões alternativas com esta versão permanece pendente.
