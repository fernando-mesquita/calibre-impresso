# calibre-impresso

Plugin do Calibre para catalogar livros físicos por meio de pequenos arquivos com metadados bibliográficos e capa, sem o texto integral do livro.

[English documentation](README.en.md)

Consulte a [especificação do formato IMPRESSO](FORMAT.md) e os [três arquivos de exemplo](example-books/).

## Formatos

| Extensão | Formato na biblioteca | Papel |
|---|---|---|
| `.impresso` | IMPRESSO | Principal |
| `.physical` | PHYSICAL | Alternativo |
| `.print` | PRINT | Alternativo |
| `.printed` | PRINTED | Alternativo |

Os quatro formatos têm a mesma implementação: internamente são pacotes EPUB válidos com metadados e, opcionalmente, capa e uma página informando que se trata de um exemplar físico. Não use o texto integral de livros como marcador. As extensões alternativas não são convertidas nem normalizadas para IMPRESSO.

## Instalação no Calibre Desktop

Gere ou baixe `ImpressoMetadataReader.zip` a partir de uma release aprovada. Nas Preferências do Calibre, escolha Plugins → Carregar plugin de um arquivo. Reinicie o Calibre se solicitado. Para testar, use uma biblioteca descartável.

## CWNG (Podman)

A partir do CWNG **v4.1.92**, há suporte nativo à ingestão de formatos personalizados sem conversão, conforme a [issue #3246](https://github.com/new-usemame/Calibre-Web-NextGen/issues/3246). Desde a v0.3.0, este projeto distribui somente o plugin do Calibre; não há patch para o CWNG. Versões anteriores do CWNG sem a configuração nativa não são contempladas pelo fluxo automático da v0.3.0.

Use uma biblioteca de teste e faça backup da configuração e da biblioteca antes de migrar.

1. Ative `-e CWA_CALIBRE_USER_PLUGINS=true` ao criar o contêiner. Preserve volumes, rede, demais variáveis e mapeamento de usuários. Não recrie um serviço em produção sem revisar sua configuração.
2. Instale a release do plugin com o usuário que realmente escreve em `/config`. Exemplo para Podman rootless com `--userns=keep-id` e nome do contêiner `cwng`:

```bash
podman exec cwng printenv CWA_CALIBRE_USER_PLUGINS
podman exec cwng id
podman exec cwng stat -c '%u:%g %a %n' /config /config/.config
```

```bash
# Na pasta que contém o arquivo ZIP da release.
podman exec -i -e HOME=/config \
  -e CALIBRE_CONFIG_DIRECTORY=/config/.config/calibre \
  cwng bash -c '
set -e
d=$(mktemp -d)
trap '\''rm -rf -- "$d"'\'' EXIT
mkdir -p "$CALIBRE_CONFIG_DIRECTORY"
backup=$(mktemp -d /config/.config/calibre-backup.XXXXXX)
cp -a "$CALIBRE_CONFIG_DIRECTORY" "$backup/config"
echo "Backup: $backup"
cat > "$d/ImpressoMetadataReader.zip"
/opt/calibre/calibre-customize -a "$d/ImpressoMetadataReader.zip"
' < ImpressoMetadataReader.zip
```

Na configuração convencional do CWNG, o usuário de serviço pode ser `abc`; nesse caso, use `podman exec -u abc` somente após verificar que ele é o usuário correto. Não force permissões ou proprietário dos volumes.

```bash
podman exec -e HOME=/config \
  -e CALIBRE_CONFIG_DIRECTORY=/config/.config/calibre \
  cwng /opt/calibre/calibre-customize -l | grep -i impresso
```

3. Nas configurações do NextGen, localize **NextGen Auto-Ingest – Extra File Extensions** e acrescente as seguintes extensões à lista existente, separadas por vírgulas:

```text
impresso, physical, print, printed
```

Salve. O CWNG admite essas extensões na pasta ingest e as importa no formato original, sem conversão. O plugin continua necessário para ler os metadados internos e a capa.

4. **Opcional — upload pela interface web:** em Administração → Editar configuração básica → Configuração de funcionalidades, localize **Formatos de arquivo de upload permitidos** (*Allowed Upload Fileformats*) e acrescente estas quatro extensões à lista existente. Não remova os formatos anteriores nem desative a verificação de tipo/conteúdo.

5. Coloque um descritor de cada formato na pasta ingest (ou teste pelo upload habilitado). Confira título, autor, capa, etiquetas e extensão preservada, mesmo com a conversão automática de EPUB ativada. Use a [lista de verificação](docs/compatibility.md).

```bash
podman logs -f cwng
```

### Migração da v0.2.0

O plugin pode ser atualizado instalando o novo ZIP com o mesmo usuário e diretório de configuração do Calibre. A instalação não remove um patch aplicado anteriormente ao CWNG.

Caso tenha usado o patch antigo, faça a migração para uma imagem oficial do CWNG v4.1.92 ou posterior, sem alterações locais nos scripts de ingestão. Revise e preserve toda a configuração e os volumes persistentes antes de recriar o contêiner, incluindo o volume de configuração com o plugin. A camada gravável anterior (e seus backups de scripts) não é preservada. Não reaplique o patch antigo. Em uma instalação que já utiliza uma imagem limpa com suporte nativo, basta configurar as extensões e atualizar o plugin. Não é necessário editar o banco de dados.

Versões anteriores do projeto permanecem documentadas no histórico; a v0.3.0 não fornece ferramentas para aplicar ou reverter patches.

## Desenvolvimento

Requer Python 3.10+ para construir e testar, sem pacotes de terceiros. A manutenção prioriza as versões atuais do Calibre e do CWNG, preservando compatibilidade incidental sem acrescentar soluções específicas para versões antigas.

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build-release.py
```

O único artefato da versão é `dist/ImpressoMetadataReader.zip`. O build verifica integridade e conteúdo do ZIP. Os testes locais verificam o contrato com a API nativa do Calibre, a delegação do stream, a propagação de erros e o empacotamento, incluindo fontes UTF-8 e a reprodutibilidade no mesmo ambiente. Não substituem [a validação no ambiente real](docs/compatibility.md).

O workflow de integração contínua (CI) executa os testes e a validação do build em pushes e pull requests para a branch main, ou por execução manual, sem publicação ou implantação automática, armazenamento de artefatos ou serviços de IA. Uma [auditoria upstream semanal separada](docs/github.md#weekly-upstream-audit) sinaliza alterações no código oficial do Calibre e do CWNG ou falhas de consulta, sem executar código externo nem atualizar ou publicar o plugin automaticamente. Não substitui testes de integração.

## Metadados e exportação

O plugin é deliberadamente somente de leitura: os metadados editados na biblioteca têm como fonte de verdade o banco de dados do Calibre. Não grava de volta no descritor original nem modifica a aplicação. A incorporação dos metadados editados à cópia baixada pela web depende do suporte de escrita do formato no Calibre/CWNG; esse comportamento não foi validado para as quatro extensões personalizadas. Preserve o banco e os arquivos da biblioteca no backup, não apenas o descritor.

## Referências e licença

- [Calibre plugin API](https://manual.calibre-ebook.com/plugins.html)
- [Calibre](https://github.com/kovidgoyal/calibre)
- [Calibre-Web NextGen](https://github.com/new-usemame/Calibre-Web-NextGen)

Projeto independente, não afiliado aos projetos acima. Licença GPL-3.0-or-later; veja [LICENSE](LICENSE).

Para preparar a publicação, consulte o [guia do GitHub](docs/github.md).

🦎
