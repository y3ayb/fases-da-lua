# As fases da Lua — e de onde você as vê

Um pequeno app interativo, feito para a sala de aula, sobre **por que a Lua tem fases** — e por que ela parece diferente dependendo de **onde no planeta você está**.

Você arrasta a Lua pela órbita e vê, lado a lado:

- a Lua **real**, com a metade sempre voltada para o Sol, vista de cima do sistema;
- a **fase aparente**: a mesma Lua, mas como você a enxerga do chão, na latitude que escolher.

## Por que isto existe

Quase todo livro desenha a Lua do jeito do **hemisfério Norte**. Mas aqui no Sul — e ainda mais perto do Equador — a gente vê a Lua "virada", a *lua-barco*, deitada. Este app deixa o aluno **escolher de onde olha** e descobrir isso com os próprios olhos, em vez de decorar.

## As três variáveis (todas discretas)

| Variável | O que muda |
|---|---|
| **Onde você está** | 5 latitudes: Círculo Polar Ártico, Trópico de Câncer, Equador, Trópico de Capricórnio, Círculo Polar Antártico |
| **Quando** | 28 dias — as quatro semanas de um ciclo lunar |
| **Distância** | 6 níveis |

## Como rodar

Precisa de **Python 3** com **Tkinter** e **Pillow**:

```bash
pip install pillow
python3 teste_luas.py
```

Para gerar uma imagem sem abrir a janela: `python3 teste_luas.py --preview`.

## Licença

[MIT](LICENSE) — use, modifique, leve para a sua aula.

---

Feito por um professor de matemática que gosta de Lua. 🌙
