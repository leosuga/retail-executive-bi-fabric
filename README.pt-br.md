# Executive Retail Intelligence & Microsoft Fabric Lakehouse (PT-BR)

> **English Version:** [Read the English README (`README.md`)](README.md)
>
> **Demo Interativa Ao Vivo (1 clique):** [Abrir War Room Executivo, Ponte PVM & Torre de Controle ↗](https://lsanalytics.ia.br/demos/retail-executive-bi/) · [Case completo](https://lsanalytics.ia.br/cases/01-executive-retail-intelligence)

Camada executiva de **BI, Modelagem Semântica e Microsoft Fabric Lakehouse** construída diretamente sobre os dados Gold do [**`retail-modern-data-platform` (P0.1)**](https://github.com/leosuga/retail-modern-data-platform). Projetada para responder às três perguntas que definem o lucro no varejo em menos de 30 segundos:
1. **Onde estamos perdendo margem?** (Cascata aditiva **Price-Volume-Mix** em 4 fatores — Volume, Preço, Inflação de CMV via SCD2 e Mix — com resíduo `R$ 0,00`).
2. **Onde o capital de giro está travado ou perdendo venda?** (**GMROI anualizado**, **Risco de Ruptura Curva A em 7 dias**, **Excesso Curva C**, **Estoque Fantasma** e **Ciclo Financeiro PME vs. PMP**).
3. **Quais fornecedores estão causando ruptura nas lojas?** (Ranking de **OTIF**, **Fill Rate** e **Valor de Corte**).

---

## Visão de Arquitetura (Fabric Lakehouse + Power BI `.pbip` / TMDL)

![Microsoft Fabric Lakehouse and Power BI PBIP Architecture](docs/assets/fabric_bi_architecture.svg)

---

## Resultados Executivos Verificados (Sobre os Dados Gold do P0.1)

| Tela Executiva | Indicador | Resultado Medido |
| :--- | :--- | :--- |
| **1. War Room C-Level** | Receita Líquida Faturada (`180d`) | `R$ 2.048.995,60` (`100,0%` Same-Store Eligible) |
| **1. War Room C-Level** | Margem Bruta Histórica (SCD2) | `R$ 456.460,78` (`22,28%` · SCD2 protegeu `R$ 101.631,75`) |
| **1. War Room C-Level** | GMROI Anualizado & Ciclo | `0,21x` (`Estoque Médio: R$ 4.514.560,89`) · PME `38,1d` vs. PMP `43,8d` (`+5,6d`) |
| **2. Decomposição PVM** | Variação `Mai–Jul` → `Ago–Out 2026` | `R$ 261.714,08` → `R$ 194.746,70` (**`R$ -66.967,38`**) |
| **2. Decomposição PVM** | Fatores Aditivos | Volume `+R$ 15.890,18` · Preço `+R$ 21.377,49` · **CMV `-R$ 95.814,45`** · Mix `-R$ 8.420,60` (**Resíduo: `R$ 0,00`**) |
| **3. Torre Estoque & OTIF** | Risco Atual & Fornecedores | `9` SKUs Curva A em ruptura (`R$ 117.019,62` em risco 7d) · `R$ 1.576.133,69` excesso Curva C · `34` eventos fantasma · `65,00%` OTIF (`3` fornecedores <70%) |

---

## Como Executar Localmente

```bash
# 1. Calcular KPIs, validar fechamento PVM (resíduo R$ 0,00) e gerar demo HTML interativa
python -m src.cli run-all

# 2. Rodar testes automatizados e linter
pytest tests -q
ruff check src tests
```
