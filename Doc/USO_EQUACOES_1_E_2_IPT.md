# Como as equações 1 e 2 do IPT foram usadas

Fontes do código: `pipeline_cetesb.py` (`predict_pfthm_ipt`), `avaliar_modelos_ipt.py`,
`recalibrar_pfthm.py` (`design`, `fit_model`, `calibrate`) e `modelo_pfthm_mapa.py`.
Documentos relacionados: `pipeline/MODELOS_IPT_COD.md`, `pipeline/RECALIBRACAO_PFTHM.md`,
`RECALIBRACAO_EQUACAO2_IPT.md`.

As duas equações aparecem no projeto em **três papéis distintos**:

1. aplicação direta, com os coeficientes originais (pipeline histórico);
2. formas funcionais cujos coeficientes foram reestimados (recalibração);
3. referências de comparação nos testes reservados da recalibração.

## 1. O que são as equações

Ambas vêm do RT IPT 125967-205 (seção 3, tabela 1, linhas 1 e 2, p. 13 do PDF).
Cada uma foi ajustada originalmente em **um único ponto de monitoramento**:

| Eq. | Ponto de origem | Fórmula (PFTHM em µg/L, COD em mg/L) | R² original |
|---|---|---|---:|
| 1 | ANOR02300 | `235 + 15,9·COD + 282·JFM` | 81,5% |
| 2 | ARPE02800 | `−1983 + 669·COD − 43,3·COD²` | 62,0% |

- `COD` é carbono orgânico dissolvido (mg/L).
- `JFM` vale 1 em janeiro–março e 0 nos demais meses (sazonalidade).
- O termo escrito `DOC²` na equação 2 foi interpretado como `COD²` (sigla inglesa do
  mesmo analito). A interpretação está explícita no código e **não foi confirmada**
  com a base original do estudo.
- O intervalo de COD usado na calibração original não foi recuperado; um resultado
  positivo, sozinho, não garante que a aplicação esteja no domínio histórico.

## 2. Uso 1 — aplicação direta, sem recalibração

Função `predict_pfthm_ipt` em `pipeline_cetesb.py`. As duas equações são calculadas
**com os coeficientes originais, em todos os pontos com COD exato** — não apenas nos
dois pontos de origem —, por solicitação do usuário. Fora dos pontos originais o
resultado é tratado como extrapolação experimental não validada.

### Regras de entrada

- Só é admitido COD medido, finito e ≥ 0. Nunca se deriva COD de COT, nem quando o
  fator de censura é solicitado.
- A equação 1 exige data de coleta para calcular o JFM; sem data o status fica
  `Indeterminado: data necessária para JFM`.
- A equação 2 depende apenas do COD.

### Saídas por equação

| Coluna | Conteúdo |
|---|---|
| `pfthm_modelo_1_ipt_bruto_ug_l` | Resultado matemático da eq. 1, inclusive negativo |
| `pfthm_modelo_2_ipt_bruto_ug_l` | Resultado matemático da eq. 2, inclusive negativo |
| `pfthm_modelo_1_ipt_ug_l` | Eq. 1 apenas quando finita e ≥ 0 |
| `pfthm_modelo_2_ipt_ug_l` | Eq. 2 apenas quando finita e ≥ 0 |

### Seleção operacional

- **Equação 2 em ARPE02800; equação 1 em todos os demais pontos.**
- É uma convenção fixa que preserva a equação original em cada ponto de origem. Não é
  escolha estatística do melhor modelo, não há média entre as duas e não há troca
  automática quando a escolhida produz resultado rejeitado.
- `modelo_pfthm_ipt` identifica a equação escolhida (`IPT-T1-1-ANOR02300` ou
  `IPT-T1-2-ARPE02800`); `pfthm_ipt_bruto_ug_l` guarda o resultado bruto e
  `pfthm_predito_ipt_ug_l` o resultado aceito.
- `aplicacao_modelo_pfthm` distingue "Ponto original da equação selecionada" de
  "Extrapolação para outro ponto". `status_modelo_pfthm` distingue indisponibilidade,
  rejeição e estimativa experimental.
- `pfthm_final_ug_l` prioriza o PFTHM medido e só é preenchido pela estimativa na
  ausência de medição (`origem_pfthm` = "Estimado IPT COD").

### Avaliação desse uso (`avaliar_modelos_ipt.py`)

Sem alterar coeficientes, comparam-se previsão e PFTHM medido na mesma coleta a
partir de 01/01/2013 (posterior ao relatório). As métricas usam **todos os
resultados brutos**, inclusive negativos, para não esconder falhas por filtragem.

Nos pontos de origem:

| Ponto | Pares | MAE (µg/L) | RMSE (µg/L) | Viés (µg/L) | R² |
|---|---:|---:|---:|---:|---:|
| ANOR02300 (eq. 1) | 16 | 99,94 | 155,63 | −34,51 | −0,169 |
| ARPE02800 (eq. 2) | 54 | 287,62 | 460,51 | −226,42 | −0,835 |

Transferidas aos outros pontos com pares exatos:

| Equação | Pares | Pontos | MAE (µg/L) | RMSE (µg/L) | R² | Negativos |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 4.753 | 112 | 146,60 | 208,40 | 0,039 | 0 |
| 2 | 4.715 | 112 | 1.029,06 | 21.435,36 | −10.415,253 | 2.647 |

R² negativo significa erro quadrático maior do que o de usar a média das observações
como previsão constante. O termo quadrático da equação 2 produz valores extremos e
negativos fora da faixa de COD em que foi ajustada. Por isso as saídas são
classificadas como **experimentais e inadequadas para decisão regulatória**.

## 3. Uso 2 — formas funcionais recalibradas

Script `recalibrar_pfthm.py`. Aqui as equações não entram com seus coeficientes, mas
com sua **estrutura**:

| Candidato | Estrutura | Forma |
|---|---|---|
| `modelo1` | `linear_jfm` | `a + b·COD + c·JFM` (forma da eq. 1) |
| `modelo2` | `quadratico` | `a + b·COD + c·COD²` (forma da eq. 2) |
| `misto_lambda_{1,10,100,1000}` | `misto` | linear + JFM + intercepto por ponto, com penalização ridge λ |

### Método de ajuste

- Mínimos quadrados ordinários (`np.linalg.lstsq`), sem pesos nem regularização nos
  coeficientes globais; nos modelos mistos apenas os interceptos por ponto são
  penalizados.
- O COD é padronizado, `z = (COD − média)/desvio`, por estabilidade numérica. O ajuste
  em `z` é equivalente ao ajuste em COD; os coeficientes são depois reconvertidos
  algebricamente para as unidades originais (ver `RECALIBRACAO_EQUACAO2_IPT.md`).
- Alvo exclusivamente `pfthm_observado_ug_l`; nunca `pfthm_final_ug_l` nem previsões
  históricas. Nenhum extremo foi removido com base no erro.

### Protocolo fixado antes do ajuste

- Pontos divididos em 5 grupos por SHA-256 do código: grupo 0 = teste espacial,
  grupo 1 = validação espacial, grupos 2–4 = desenvolvimento.
- Treino: grupos 2–4, coletas ≤ 2020. Validação temporal: grupos 2–4, 2021–2022.
  Validação espacial: grupo 1, ≤ 2022.
- Seleção pela menor média dos RMSE brutos das duas validações.
- Reajuste final do modelo escolhido com todos os dados ≤ 2022 dos grupos 1–4
  (3.322 coletas, 82 pontos). Testes reservados (temporal ≥ 2023; espacial grupo 0)
  nunca participam de ajuste nem de seleção.

### Resultado

O `modelo2` quadrático foi selecionado (RMSE médio de validação 164,29 µg/L, contra
166,29 do melhor misto e 173,92 do linear).

```text
Eq. 1 original:        PFTHM = 235     + 15,9·COD      + 282·JFM
Modelo 1 recalibrado:  PFTHM = 240,13  + 15,06·COD     + 109,38·JFM

Eq. 2 original:        PFTHM = −1983   + 669·COD       − 43,3·COD²
Modelo 2 recalibrado:  PFTHM = 152,95  + 45,81·COD     − 0,2807·COD²   (selecionado)
```

O coeficiente quadrático recalibrado é cerca de 150 vezes menor em módulo que o
original, o que elimina a queda para valores negativos com COD moderado. A previsão
recalibrada só é aceita se for finita, ≥ 0 e com COD entre 1 e 159 mg/L (faixa do
conjunto de ajuste).

## 4. Uso 3 — referências nos testes reservados

Dentro de `calibrate`, as equações originais são recalculadas nos conjuntos de teste
(`ipt_historico_1`, `ipt_historico_2`) e pontuadas lado a lado com os modelos
recalibrados e com a média do conjunto de ajuste. Elas **não concorrem à seleção**;
servem apenas como baseline.

| Teste | Modelo | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| Temporal (1.105 coletas) | Média do ajuste | 150,70 | 225,01 | −0,019 |
| Temporal | IPT eq. 1 | 153,75 | 218,85 | 0,036 |
| Temporal | IPT eq. 2 | 474,93 | 675,31 | −8,183 |
| Temporal | Quadrático recalibrado | 120,69 | 188,09 | 0,288 |
| Espacial (1.170 coletas) | Média do ajuste | 168,22 | 244,43 | −0,017 |
| Espacial | IPT eq. 1 | 161,69 | 235,86 | 0,053 |
| Espacial | IPT eq. 2 | 1.578,27 | 31.767,87 | −17.184,853 |
| Espacial | Quadrático recalibrado | 131,84 | 204,25 | 0,290 |

Mesmo o modelo selecionado deixa cerca de 71% da variabilidade sem explicação e
subestima em média ~22 µg/L; a melhora sobre as equações originais é relevante, mas
parcial.

## 5. Situação atual no mapa

- A camada padrão **PFTHM medido ou recalibrado** usa a medição exata e, na ausência
  dela, o quadrático recalibrado da mesma coleta (`modelo_pfthm_mapa.py`, coeficientes
  congelados; não retreina ao abrir o mapa).
- As equações 1 e 2 originais e sua seleção operacional continuam disponíveis como
  opções rotuladas **comparação IPT histórico** e na tabela `predicoes_risco_thm`,
  para auditoria. Não são mais usadas como fallback de preenchimento.
- A conversão PFTHM → THM na ETA (`max(0, (PFTHM − 21,334)/4,4)`) não foi recalibrada
  e nenhuma probabilidade de risco é calculada.

## Resumo

| Papel | Coeficientes | Onde | Finalidade |
|---|---|---|---|
| Aplicação direta | Originais do IPT | `pipeline_cetesb.py` | Preencher PFTHM ausente (seleção histórica), com transferência marcada como experimental |
| Forma funcional | Reestimados por OLS | `recalibrar_pfthm.py` | Candidatos `modelo1` e `modelo2`; o quadrático foi selecionado |
| Baseline | Originais do IPT | `recalibrar_pfthm.py` (testes) | Mostrar o ganho do recalibrado sobre as equações históricas |
