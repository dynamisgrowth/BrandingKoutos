# BrandingKoutos

Branding oficial de posts da **Kouto's Hamburgueria** ([@koutoshamburgueria](https://instagram.com/koutoshamburgueria)), feito pela Dynamis.
Aprovado em **13/12/2026** a partir do stories "DIVIDIR? NEM PENSAR".

![Stories oficial](pecas/2026-12-stories-dividir-nem-pensar/stories-1080x1920.png)

## Regras do branding

| Elemento | Padrão |
|---|---|
| Fundo | Preto puro, muito espaço vazio. Comunicação direta, visual premium. |
| Cores | Preto `#0D0D0D`/`#000`, laranja `#F77B12`, branco `#FFFFFF` (design system em `referencias/`). |
| Logo | Só o **K** laranja, pequeno e isolado no topo (sem "Kouto's Hamburgueria" embaixo). No stories: ~112 px de largura, a 168 px do topo, bem afastado do título. |
| Título | Anton, caixa alta. Linha 1 branca e menor (pergunta), linha 2 laranja e grande (resposta). Engrossado com contorno da própria cor. **Sem neon.** |
| Produto | **Hambúrgueres sempre GRANDES** — quase da altura do copo, ocupando a largura — pra remeter fome. Sem distorcer nem redesenhar: recortar e ampliar o burger da própria foto, com sombra de contato. |
| @ | `@KOUTOSHAMBURGUERIA` em Oswald 600, ~50 px, **branco puro, sem neon**, no preto abaixo da madeira. |
| Destaque | O laranja aparece só no K e na linha principal do título. Sem faixas, molduras ou partículas extras. |
| Área segura (stories) | Texto entre 250 e 1580 px (fora da barra do perfil e da barra de mensagem). Só o K pode subir até 160 px. |
| Copy | Definida peça a peça pelo Pedro. Não inventar chamada, preço nem promoção. |

## Como gerar uma peça nova

Cada peça fica em `pecas/<data>-<nome>/`, com o PNG final e a pasta `fonte/`.

Rodar dentro de `fonte/`, nesta ordem (Python com `pillow`, `opencv-python-headless`, `numpy` e `playwright`, com o Chrome instalado):

1. `retocar_copos.py` — tira manchas das faixas dos copos (gera `foto-retocada.png`).
2. `recortar_burgers.py` — recorta os burgers (gera `burgers-mascara.png`). Ajuste as elipses e retângulos para a foto nova.
3. `ampliar_burgers.py` — amplia os burgers e recoloca na tábua (`ESCALA`, `BASE_Y`), gerando `foto-composta.png`.
4. `gerar.py` — monta o stories 1080×1920, confere a área segura e salva o PNG.

Para trocar a copy, edite os textos de `.t1` e `.t2` em `gerar.py`.

## Estrutura

- `logo/` — K isolado, selo completo, wordmark e K + wordmark.
- `pecas/` — peças aprovadas com seus geradores.
- `referencias/` — design system da Kouto's (PDF).
- `conversa/` — conversa completa em que o branding foi construído.
