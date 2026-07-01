# caracteres

Um seletor de caracteres Unicode em um único arquivo HTML, com a estética do macOS e dos SF Symbols. Abra e use — sem build, sem dependências.

## Funcionalidades

- 🗂️ **22 blocos Unicode** (~8.744 caracteres): Pictogramas, Dingbats, Setas, Matemática, Música, Braille, Jogos, Alquimia, Grego, Cirílico, Árabe, Hebraico, Yi, Vai, Glagolítico, Copta, amostra CJK e mais.
- 🪟 **Layout de 3 painéis**: barra lateral → grade → inspetor.
- 🔍 **Busca** por nome, código hexadecimal ou pelo próprio caractere.
- ⭐ **Favoritos e recentes**, persistidos em `localStorage`.
- 🎨 **Alternância Cor/Mono** para visualizar glifos coloridos ou monocromáticos.
- 📋 **Clique para copiar**, com confirmação por toast.
- ⌨️ **Navegação completa por teclado** e suporte a acessibilidade (a11y).
- 🔡 **Estabilização de fonte por bloco** via `@font-face` com `unicode-range`.
- 📥 **Importação de fontes em tempo de execução** (`.ttf` / `.otf` / `.ttc`), com parser de `cmap` em JS puro e armazenamento em IndexedDB.

## Demo ao vivo

Acesse a versão hospedada no GitHub Pages:

**https://lanabiatriz2001-ai.github.io/caracteres/**

## Como usar

Não há instalação. Você pode:

- Abrir o arquivo `index.html` diretamente no navegador, **ou**
- Acessar a [demo ao vivo](https://lanabiatriz2001-ai.github.io/caracteres/).

## Importar suas próprias fontes

Você pode adicionar fontes próprias para explorar seus glifos:

- Arraste e solte um arquivo de fonte sobre a janela, **ou** use o botão **+ Fonte**.
- Formatos aceitos: `.ttf`, `.otf` e `.ttc`.
- As fontes são processadas localmente (parser de `cmap` em JS) e ficam guardadas no **IndexedDB** do seu navegador.
- Nada é enviado para servidor algum — suas fontes nunca saem do seu computador.

## Fontes incluídas

O projeto já vem com fontes de ícones gratuitas e de licença permissiva:

- **Material Symbols** (Outlined / Rounded / Sharp) — Apache-2.0
- **Material Icons** — Apache-2.0
- **Font Awesome Free** — OFL-1.1
- **Devicons** — MIT
- **Octicons** — MIT
- **CAT Pfeile** — OFL-1.1
- **Arrows** — domínio público
- **Tabler Icons** — MIT
- **Phosphor** — MIT
- **Bootstrap Icons** — MIT

## Build

O projeto é gerado a partir de um script Python. Para regenerar o `index.html`:

```bash
python3 build_picker.py
```

O script só precisa da pasta `FONTES/` para empacotar as fontes incluídas.

## Tecnologia

JavaScript puro (vanilla JS), sem dependências em tempo de execução. Basta um navegador moderno.

## Licença

- Código: **MIT**.
- Fontes de terceiros: sob suas próprias licenças — veja [`NOTICE.md`](NOTICE.md).

## Autoria

Feito por **Lana Beatriz**.

---

## English

**caracteres** is a standalone, single-file HTML Unicode character picker with a macOS / SF Symbols aesthetic — no build step and no runtime dependencies (just open `index.html`).

It bundles 22 Unicode blocks (~8,744 characters) in a three-pane layout (sidebar → grid → inspector), with search by name/hex/char, favorites and recents (`localStorage`), a Color/Mono toggle, click-to-copy with toast, full keyboard navigation and a11y, and per-block font stabilization via `@font-face` `unicode-range`. You can import your own fonts (`.ttf` / `.otf` / `.ttc`) at runtime — they are parsed by an in-JS `cmap` parser and stored locally in IndexedDB, never uploaded. Bundled free icon fonts include Material Symbols/Icons (Apache-2.0), Font Awesome Free (OFL-1.1), Devicons (MIT), Octicons (MIT), CAT Pfeile (OFL-1.1), and Arrows (public domain).

Live demo: **https://lanabiatriz2001-ai.github.io/caracteres/** · Rebuild with `python3 build_picker.py` · Code is MIT; third-party fonts under their own licenses (see [`NOTICE.md`](NOTICE.md)). Made by Lana Beatriz.