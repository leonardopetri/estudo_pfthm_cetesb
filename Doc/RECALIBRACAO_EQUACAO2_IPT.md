# Recalibração da equação 2 do IPT (modelo quadrático de PFTHM)

Fonte do código: `recalibrar_pfthm.py` (funções `design`, `fit_model`, `calibrate`).

A equação histórica do IPT é

```
PFTHM = -1983 + 669·COD - 43,3·COD²
```

A recalibração mantém a forma funcional (quadrática em COD) e reestima apenas os três
coeficientes. No código, esse modelo é o `modelo2`, estrutura `"quadratico"`.

## 1. Método de ajuste: mínimos quadrados ordinários (OLS), sem regularização

### 1.1 O problema resolvido

Queremos estimar `a, b, c` em

```
PFTHM = a + b·COD + c·COD²
```

a partir de `n` pares medidos `(COD_i, PFTHM_i)`. OLS escolhe `a, b, c` que minimizam a
soma dos erros ao quadrado:

```
min  Σ_i ( PFTHM_i − (a + b·COD_i + c·COD_i²) )²
```

Não há peso diferente por observação nem termo de penalização sobre o tamanho dos
coeficientes: é a regressão polinomial mais básica.

### 1.2 Padronização do COD (variável `z`)

Em vez de montar a matriz com `COD` e `COD²` diretamente, o código cria

```python
z = (COD − centro_cod) / escala_cod          # recalibrar_pfthm.py, linha 66
```

onde `centro_cod` é a média e `escala_cod` o desvio-padrão (`ddof=0`) do COD no conjunto
de ajuste (linhas 79–80). A matriz de projeto `X` tem, para cada coleta `i`, a linha
`[1, z_i, z_i²]` (função `design`, linhas 65–71).

Motivo: numérico, não estatístico. Se COD varia, por exemplo, entre 2 e 15 mg/L, COD²
varia entre 4 e 225; as colunas `1`, `COD`, `COD²` ficam fortemente correlacionadas e em
escalas muito diferentes, o que deixa a matriz mal condicionada e sujeita a erro de
arredondamento. Com `z` centrado (média ≈ 0, desvio ≈ 1), `z` e `z²` ficam quase
descorrelacionados e em escala comparável. O ajuste em `z` é matematicamente equivalente
ao ajuste em `COD` (mudança linear de variável); nenhuma informação se perde.

### 1.3 Solução via `np.linalg.lstsq`

Com `X` (n × 3) e o vetor-alvo `y` = PFTHM observado, a linha 93 executa

```python
beta = np.linalg.lstsq(matrix, target, rcond=None)[0]
```

Isso resolve `min ‖Xβ − y‖²` e devolve `β = [β0, β1, β2]`, os coeficientes na escala
padronizada:

```
PFTHM ≈ β0 + β1·z + β2·z²
```

Internamente o NumPy usa decomposição SVD (LAPACK `gelsd`), forma numericamente robusta
de resolver mínimos quadrados — equivale à fórmula clássica `β = (XᵀX)⁻¹Xᵀy`, mas sem
inverter explicitamente a matriz.

Sobre `lambda = 0`: `fit_model` é compartilhada com o modelo misto. Para o misto, o código
acrescenta linhas extras à matriz (`np.sqrt(penalty)` na diagonal, linhas 88–92), o que
implementa regressão ridge sobre os interceptos por ponto. Para o `modelo2` quadrático
esse bloco é pulado (`structure != "misto"`) e `penalty = 0.` (linha 130); o resultado é
OLS puro.

### 1.4 Conversão para unidades originais (expansão algébrica)

O relatório precisa dos coeficientes em termos de COD (mg/L) para comparação com a
equação histórica. Basta substituir `z = (COD − m)/s` (com `m` = centro, `s` = escala) e
expandir:

```
PFTHM = β0 + β1·(COD − m)/s + β2·(COD − m)²/s²

      = β0 + (β1/s)·COD − (β1·m/s) + (β2/s²)·(COD² − 2m·COD + m²)

      = [β0 − β1·m/s + β2·m²/s²]                 ← intercepto
      + [β1/s − 2·β2·m/s²]·COD                   ← coeficiente de COD
      + [β2/s²]·COD²                             ← coeficiente de COD²
```

É exatamente o que as linhas 97–98 calculam:

```python
"intercepto":   beta[0] - beta[1]*center/scale + beta[2]*center**2/scale**2
"cod":          beta[1]/scale - 2*beta[2]*center/scale**2
"cod_quadrado": beta[2]/scale**2
```

Isso é uma identidade algébrica, não um novo ajuste: a curva em unidades originais é a
mesma curva ajustada em `z`, apenas reescrita. Por isso a predição (linha 109) pode usar
`β` padronizado sem divergir dos coeficientes relatados.

### 1.5 O que fica guardado no modelo

Além de `coeficientes_padronizados` e `coeficientes_unidades_originais`, o dicionário do
modelo (linhas 77–85) guarda:

- `centro_cod`, `escala_cod`: necessários para reaplicar a padronização em dados novos;
- `cod_min`, `cod_max`: faixa de COD do ajuste, que define o domínio de aceitação da
  previsão;
- `pontos_ajuste`, `n_ajuste`, `ultima_data_ajuste`: rastreabilidade do conjunto usado.

## 2. Dados usados no ajuste

- Somente pares medidos exatos: COD finito ≥ 0 e PFTHM observado
  (`pfthm_observado_ug_l`) finito ≥ 0; nunca `pfthm_final_ug_l` (linhas 35–48).
- Nenhuma remoção de outliers baseada no erro.

## 3. Protocolo de partição (fixado antes do ajuste)

Função `split_masks` (linhas 51–62):

- Pontos divididos em 5 grupos por hash SHA-256 do código do ponto:
  grupo 0 = teste espacial, grupo 1 = validação espacial, grupos 2–4 = desenvolvimento.
- Treino: grupos 2–4, coletas ≤ 2020.
- Validação temporal: grupos 2–4, 2021–2022. Validação espacial: grupo 1, ≤ 2022.
- Seleção do modelo entre `modelo1` (linear + JFM), `modelo2` (quadrático) e modelos
  mistos com interceptos por ponto penalizados (λ ∈ {1, 10, 100, 1000}) pela menor
  média dos RMSE das duas validações (linhas 130–142).
- Reajuste final: mesmo OLS, com todos os dados ≤ 2022 dos grupos 1–4 — nunca com o
  grupo 0 nem com dados ≥ 2023 (linhas 143–146).
- Testes reservados (temporal ≥ 2023 e espacial grupo 0) apenas avaliam; nunca escolhem
  parâmetros. Neles o modelo recalibrado é comparado às equações históricas 1 e 2 do IPT
  (linhas 152–162).

## 4. Domínio de aceitação da previsão

A previsão é aceita apenas se for finita, ≥ 0 e com COD dentro de `[cod_min, cod_max]`
do conjunto de ajuste; fora disso apenas a coluna bruta fica disponível, para auditoria.

## Resumo

Regressão polinomial de 2º grau por OLS, feita numa variável padronizada por
estabilidade numérica, com os coeficientes depois reescritos na escala original de COD
por simples substituição algébrica. Foi o `modelo2` quadrático o selecionado na
execução documentada em `TUTORIAL_REPRODUCAO.md`.
