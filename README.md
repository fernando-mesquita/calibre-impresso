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

O CWNG possui filtros próprios. Além do plugin, o fluxo automático de ingestão necessita do patch enquanto não existir suporte nativo adequado.

**Atenção:** o patch altera somente scripts da camada gravável do contêiner; não modifica a imagem original, volumes ou SQLite. Faça backup da biblioteca e da configuração antes de testar. A versão 0.2.0 ainda precisa de validação integrada para as quatro extensões.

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

3. Verifique e aplique o patch independente:

```bash
chmod +x cwng-patch.sh
./cwng-patch.sh check --container cwng
./cwng-patch.sh apply --container cwng --restart
```

4. **Opcional — upload pela interface web:** em Administração → Editar configuração básica → Configuração de funcionalidades, localize **Formatos de arquivo de upload permitidos** e acrescente à lista existente, sem remover os formatos anteriores:

```text
,impresso,physical,print,printed
```

Salve a configuração e teste com **Enviar livros**. Não desative a verificação de tipo/conteúdo. O upload pela interface usa o mesmo ingest; a configuração não substitui o patch nem o plugin.

5. Coloque um pacote de teste (veja [livros de exemplo](example-books/)) na pasta ingest ou envie pela interface e inspecione os logs e a ficha.

```bash
podman logs -f cwng
```

O comando `check` é somente leitura (e é o padrão). `apply` e `revert` não reiniciam o serviço sem a opção explícita `--restart`. O patch usa Python já existente dentro do contêiner; não requer Python no host, sudo ou um novo contêiner.

### Atualizações e reversão

Após **recriar** o contêiner a partir de uma imagem atualizada, execute primeiro `check`. Se compatível, reaplique `apply --restart`. Pare se houver incompatibilidade; não amplie o patch cegamente. O plugin instalado em `/config` deve permanecer se esse volume persistir.

```bash
./cwng-patch.sh revert --container cwng --restart
```

A reversão restaura os backups exatos de antes do patch 0.2.0, inclusive o patch anterior de formato único se já existia. Backups ficam na camada do contêiner, não sobrevivem à sua remoção. O patch não remove os registros bibliográficos importados. Para remover o plugin use a interface do Calibre ou `calibre-customize -r "Impresso Metadata Reader"` com a configuração e usuário corretos.

## Desenvolvimento

Requer Python 3.10+ e Bash para construir e testar, sem pacotes de terceiros.

```bash
python3 -m unittest discover -s tests -v
bash -n scripts/cwng-patch.sh
python3 scripts/build-release.py
```

Os artefatos são gerados em `dist/`. O plugin utiliza a API nativa de metadados do Calibre; testes locais simulam essa API e validam o patch contra fixtures sintéticas, não substituem [a validação no ambiente real](docs/compatibility.md).

## Referências e licença

- [Calibre plugin API](https://manual.calibre-ebook.com/plugins.html)
- [Calibre](https://github.com/kovidgoyal/calibre)
- [Calibre-Web NextGen](https://github.com/new-usemame/Calibre-Web-NextGen)

Projeto independente, não afiliado aos projetos acima. Licença GPL-3.0-or-later; veja [LICENSE](LICENSE).

Para preparar a publicação, consulte o [guia do GitHub](docs/github.md).

🦎
