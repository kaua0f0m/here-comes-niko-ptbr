# Ferramentas de desenvolvimento

- `extrair.py`: extrai os `Text*_en.json` / `_jpn.json` originais dos bundles do jogo e gera `_bundles.json` (qual bundle tem cada texto). Ajuste o caminho `G` para a sua instalação.

Regras usadas na tradução: traduzir só `value`; manter intactos os códigos `##...;` (`##newbox;`, `##talkerimgN;`, `##nameXxx;`, `##fx..;`, `##sp..;` etc.) e as tags; nomes de personagens e lugares ficam em inglês; falas curtas, porque as caixas de diálogo são pequenas.
