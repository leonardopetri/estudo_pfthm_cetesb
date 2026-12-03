"""Roteiro de leitura e estudo de cada slide (fonte única para notas do PPTX e ROTEIRO_APRESENTACAO.md).

Cada item: titulo, tempo, conteudo (o que está no slide), fala (parágrafos para ler),
estudo (pontos a dominar, com referência aos arquivos), perguntas ((pergunta, resposta)), transicao.
Todos os números vêm de Doc/RESUMO_ARTIGO.md, Doc/pipeline/*.md e dos artefatos locais
(resultados_v2/, resultados_recalibracao/pfthm_recal_20261119T221745Z/).
"""

ROTEIRO = [
    # ------------------------------------------------------------------ 1
    {
        "titulo": "Capa",
        "tempo": "1 min",
        "conteudo": "Título, recorte (CETESB/InfoÁguas, 2010–2026, 659 pontos), cinco indicadores de escala "
                    "(659 pontos, 1.700.130 medições, 39.750 coletas, 22 UGRHIs/406 parâmetros, 5.597 pares COD–PFTHM) "
                    "e as versões dos artefatos.",
        "fala": [
            "Bom dia. Vou apresentar um trabalho de engenharia e análise de dados sobre a qualidade das águas superficiais do "
            "estado de São Paulo, construído a partir do sistema InfoÁguas da CETESB, cobrindo de 2010 a 2026.",
            "O percurso segue a ordem do próprio pipeline: contextualização do problema, extração automatizada dos dados, "
            "tratamento e principais transformações, treinamento — que aqui significa a recalibração de um modelo de potencial "
            "de formação de trialometanos a partir do carbono orgânico dissolvido — e, por fim, conclusões e limites de interpretação.",
            "Para dar a escala: são 659 pontos de monitoramento, 1,7 milhão de medições, quase 40 mil coletas e 406 parâmetros "
            "distintos. Tudo o que vou mostrar é reproduzível a partir dos artefatos versionados: o script de verificação "
            "confere 64 números do resumo e todos batem.",
        ],
        "estudo": [
            "Saber de cor os totais: 659 arquivos/pontos, 1.700.130 medições, 39.750 coletas (chave ponto+data+hora), 22 UGRHIs, 2010–2026.",
            "Versões: base de dados `2026-11-17-v4-ipt-cod` (constante `DATA_VERSION` em `pipeline_cetesb.py`); execução de recalibração "
            "`pfthm_recal_20261119T221745Z` (`modelo_pfthm_mapa.py`).",
            "Estrutura da apresentação = estrutura do `Doc/RESUMO_ARTIGO.md` (aquisição → transformações → recalibração → discussão).",
        ],
        "perguntas": [
            ("Quem são as fontes?", "CETESB/InfoÁguas (qualidade da água bruta), ANA/SNIRH (captações e ETAs) e o relatório técnico IPT 125967-205 de 2012 (equações históricas)."),
        ],
        "transicao": "Antes dos dados, vale entender por que o PFTHM importa e o que ele não é.",
    },
    # ------------------------------------------------------------------ 2
    {
        "titulo": "Contextualização: o problema e os objetivos",
        "tempo": "2 min",
        "conteudo": "Coluna esquerda: cadeia cloração → THM → padrão de 100 µg/L; definição de PFTHM como ensaio de potencial; "
                    "referência IPT 2012. Caixa laranja com o limite de leitura (PFTHM ≠ THM na torneira). "
                    "Coluna direita: os cinco objetivos numerados.",
        "fala": [
            "Trialometanos são subprodutos formados quando o cloro usado na desinfecção reage com a matéria orgânica natural da água bruta. "
            "No Brasil, o padrão de potabilidade para THM total é 100 microgramas por litro, pela Portaria GM/MS 888 de 2021.",
            "O InfoÁguas monitora o manancial; não há THM de água tratada na base. O indicador disponível é o PFTHM — potencial de formação de trialometanos. "
            "É um ensaio em que a amostra é clorada em excesso, por tempo prolongado e em condições padronizadas. Ele mede o teto de "
            "precursores presentes na água bruta; não é a concentração de THM que chega à torneira, que depende do tratamento, do "
            "desinfetante, do pH, da temperatura e do tempo de residência na rede. Essa distinção volta em todos os slides de conclusão.",
            "Em 2012, o IPT, no projeto OLGA, ajustou equações que estimam PFTHM a partir do carbono orgânico dissolvido em dois pontos "
            "de monitoramento, além de modelos logísticos de risco. Esse relatório é a referência histórica que revisitamos.",
            "Os objetivos foram cinco: construir uma base auditável de 2010 a 2026 para todo o estado; tratar censura e unidades e derivar "
            "índices sem imputação; avaliar as equações históricas fora da amostra; recalibrar a relação PFTHM–COD com um protocolo de "
            "validação fixado antes do ajuste; e publicar e visualizar tudo com verificação automatizada.",
        ],
        "estudo": [
            "Definições: THM (subproduto da cloração), PFTHM (ensaio de potencial, µg/L), COD (carbono orgânico dissolvido, mg/L), COT (total).",
            "Padrão de potabilidade: 100 µg/L de THM total (Portaria GM/MS nº 888/2021); 80 µg/L é a referência USEPA usada como limiar secundário.",
            "Reta histórica do IPT: THM = max(0, (PFTHM − 21,334)/4,4) ⇒ PFTHM 461,334 ↔ THM 100 e PFTHM 373,334 ↔ THM 80 (`Doc/METODOLOGIA_E_VALIDACAO.md`).",
            "Documentos históricos em `Doc/`: RT 125967-205 (equações na p. 13 do PDF), apresentação da fase exploratória (slide 40), MapasTHM.",
        ],
        "perguntas": [
            ("Por que não usar THM medido?", "Não existe THM medido na saída de ETA nos arquivos do InfoÁguas; `thm_eta_observado_ug_l` é nulo em todas as linhas. Seria preciso cruzar com SISAGUA/concessionárias."),
            ("O que é o limiar de 400 µg/L?", "Um proxy histórico do IPT para PFTHM elevado; não é limite legal. Fica separado no campo `excede_pfthm_400_proxy_ipt_bin`."),
        ],
        "transicao": "Para atingir esses objetivos montamos um pipeline em três blocos.",
    },
    # ------------------------------------------------------------------ 3
    {
        "titulo": "Fontes de dados e arquitetura da solução",
        "tempo": "2 min",
        "conteudo": "Três colunas — aquisição (InfoÁguas, ANA, IPT), tratamento e modelagem (reprocessar_local/pipeline_cetesb, "
                    "avaliar_modelos_ipt, recalibrar_pfthm → modelo_pfthm_mapa) e publicação/verificação (Parquet, Azure SQL, mapa Flask). "
                    "Faixa inferior com a verificação transversal (30 testes, equivalência, 64 checagens, hashes).",
        "fala": [
            "A arquitetura tem três blocos. No primeiro, aquisição: o scraper em Playwright baixa do InfoÁguas um XLSX por ponto, com manifesto "
            "e hash SHA-256; um integrador consulta a API ArcGIS da ANA para trazer 503 captações superficiais e gerar 544 relações candidatas "
            "entre pontos CETESB e ETAs; e o relatório do IPT entra como fonte das equações e limiares históricos.",
            "No segundo bloco, tratamento e modelagem: o reprocessamento local lê os 659 arquivos em paralelo, por ponto, aplicando as regras "
            "científicas definidas em pipeline_cetesb.py — censura, unidades, tabela wide, nitrogênio, IET, triagem CONAMA e as equações do IPT. "
            "Um script avalia as equações históricas após 2012 e outro faz a recalibração com partição por hash e cortes temporais; o modelo "
            "selecionado é congelado em modelo_pfthm_mapa.py para inferência, sem retreino ao abrir o mapa.",
            "No terceiro, publicação e verificação: os artefatos em Parquet com manifesto; o Azure SQL com seis tabelas analíticas mais a "
            "tabela de recalibração, publicadas por tabela temporária, conferência integral e troca transacional; e o mapa em Flask com Leaflet.",
            "Transversalmente, 30 testes unitários, um validador de equivalência entre caminhos e o verificar_conclusoes com 64 checagens "
            "garantem que código, dados e documentação contam a mesma história.",
        ],
        "estudo": [
            "Mapear cada script ao bloco: `scraper_infoaguas.py`, `baixar_todas_ugrhis.py`, `integrar_ana_etas.py` (aquisição); `reprocessar_local.py`, "
            "`pipeline_cetesb.py`, `consolidar_brutos_excel.py` (leitura rápida), `avaliar_modelos_ipt.py`, `recalibrar_pfthm.py`, `modelo_pfthm_mapa.py` (tratamento/modelos); "
            "`publicar_resultados_sql.py`, `app_mapa_sp.py`, `validar_equivalencia.py`, `verificar_conclusoes.py`, `test_validacao.py` (publicação/verificação).",
            "`pipeline_cetesb.py` reutiliza a orquestração por ponto de `reprocessar_local.py` (uma única implementação; `Doc/EQUIVALENCIA_PIPELINE.md`).",
            "Dependências fixadas em `requirements.txt` (pandas 2.1.1, numpy 1.26.0, pyarrow, SQLAlchemy 2.0.36, Playwright 1.48, Flask 3.1).",
        ],
        "perguntas": [
            ("Por que dois caminhos (local e SQL)?", "O local não lê credenciais nem publica — serve para auditoria e reprodução; o SQL publica. A equivalência integral entre eles foi validada com diferença zero."),
            ("Onde ficam as regras científicas?", "Em `pipeline_cetesb.py`; os demais scripts só orquestram, publicam ou verificam."),
        ],
        "transicao": "Começando pelo primeiro bloco: como os dados foram extraídos.",
    },
    # ------------------------------------------------------------------ 4
    {
        "titulo": "Extração automatizada do InfoÁguas (CETESB)",
        "tempo": "2 min",
        "conteudo": "Seis tópicos sobre o scraper (Playwright, janelas de 5 anos, ritmo e tentativas, validação, manifesto/atomicidade, orquestração). "
                    "Figura: coletas por ano (queda em 2020) e pontos por UGRHI (Alto Tietê 158, PCJ 112).",
        "fala": [
            "O InfoÁguas exige login e gera relatórios por ponto de monitoramento. O scraper usa Playwright com Chromium para autenticar, ler o "
            "catálogo de pontos e filtrar por UGRHI, município, sistema hídrico ou código de ponto.",
            "Para cada ponto ele faz um POST que gera o relatório e um GET que baixa o XLSX. Como o servidor limita o período a cinco anos, "
            "2010–2026 é dividido em janelas e os pedaços são mesclados em um único arquivo por ponto.",
            "O ritmo é controlado: 1,5 segundo entre requisições, até três tentativas com novo login, pausa de três a seis minutos após três "
            "falhas seguidas e interrupção após oito — o servidor é instável e isso evita derrubar a sessão.",
            "Cada download é validado: o código do ponto tem que ser o solicitado, as datas têm que estar dentro da janela e a estrutura tabular "
            "tem que estar completa. Só mensagens explícitas do portal — como “não existem informações para o período” — são aceitas como "
            "janela vazia; erro HTTP ou mensagem ambígua geram nova tentativa, nunca um falso vazio.",
            "O arquivo é gravado de forma atômica e acompanhado de um manifesto com SHA-256, janelas e data da extração. Isso permite retomar "
            "execuções interrompidas: arquivos com manifesto válido são pulados. O orquestrador percorre as 22 UGRHIs com pausas aleatórias.",
            "O resultado: 659 pontos, 1,7 milhão de medições, 39.750 coletas. No gráfico, a cobertura anual é estável em torno de 2 a 3 mil "
            "coletas, com queda em 2020; o Alto Tietê concentra 158 pontos e a bacia PCJ, 112.",
        ],
        "estudo": [
            "Constantes do scraper: `MAX_JANELA_ANOS = 5`, `REQUEST_DELAY_S = 1.5`, `MAX_RETRIES = 3`, `FALHAS_PARA_PAUSA = 3` (pausa 180–360 s), `FALHAS_PARA_ABORTAR = 8`, `REQUEST_TIMEOUT_MS = 90000`.",
            "Lista fechada de mensagens de “sem dados” em `_check_modal_response`; novas mensagens só entram após verificação manual (não generalizar por palavras soltas).",
            "`download_point`: valida com `clean_raw_frame`, confere ponto e datas, grava `.partial.xlsx` → `os.replace`, escreve `.download.json` (sha256, janelas, extraido_em). `--overwrite` preserva o arquivo antigo até validar o novo.",
            "Catálogo salvo em `pontos_monitoramento.csv`; `_parse_catalog` falha se os códigos ocultos (`cod_interaguas`) estiverem desalinhados ou duplicados.",
            "Reextração em outra data muda totais e métricas (portal recebe dados novos) — ver `Doc/TUTORIAL_REPRODUCAO.md`, seção 9.",
        ],
        "perguntas": [
            ("Quanto tempo leva a extração completa?", "Horas (22 UGRHIs, ~659 pontos, 4 janelas por ponto, pausas). Por isso o zip com os 659 XLSX é o caminho recomendado para reprodução exata."),
            ("Por que a queda de coletas em 2020?", "O dado mostra 1.279 coletas em 2020 contra ~2.900 em 2019; a causa não foi investigada neste trabalho — não afirmar motivo."),
        ],
        "transicao": "Esses 659 arquivos têm um formato longo bem definido — e regras duras de integridade.",
    },
    # ------------------------------------------------------------------ 5
    {
        "titulo": "Dados brutos: estrutura e regras de integridade",
        "tempo": "1,5 min",
        "conteudo": "Tabela com os 26 campos do formato longo exemplificados por uma linha real (ABAN02790); notas sobre chave de coleta, "
                    "406 parâmetros, conversão GMS→decimal e igualdade dos dois leitores. À direita, sete regras que interrompem o processamento.",
        "fala": [
            "Cada linha do XLSX é uma medição: ponto, data e hora da coleta, parâmetro, sinal, valor, unidade, tipo de parâmetro, além de metadados "
            "do ponto — sistema hídrico, tipo lótico ou lêntico, classe de enquadramento, UGRHI, município, coordenadas em graus-minutos-segundos, "
            "altitude e indicador de captação. A chave de coleta é ponto, data e hora.",
            "Dois detalhes de engenharia: as coordenadas são convertidas para decimal com sinal negativo, por estarmos no hemisfério sul e a oeste; "
            "e, como o pandas é lento para 659 planilhas, há um leitor rápido que lê o XML do XLSX diretamente — os dois leitores foram comparados "
            "nos 659 arquivos e produzem exatamente as mesmas 1.700.130 medições.",
            "As regras de integridade seguem um princípio: interromper em vez de agregar silenciosamente. Duplicidade por ponto, data, hora e parâmetro "
            "interrompe; data inválida interrompe; unidade incompatível para o mesmo parâmetro interrompe. Hora ausente é preservada como nula, não inventada.",
            "Um caso real: os ensaios de mutagenicidade TA98 e TA100 com e sem ativação metabólica S9 colidiam após a normalização dos nomes — passaram "
            "a ser variáveis distintas. E todo reprocessamento gera um manifesto com o SHA-256 de cada XLSX e dos scripts; os brutos nunca são alterados "
            "e os artefatos anteriores viram backup datado.",
        ],
        "estudo": [
            "Campos obrigatórios conferidos por `clean_raw_frame`: codigo_ponto, data_coleta, hora_coleta, parametro, sinal, valor, unidade, altitude, latitude, longitude.",
            "`parse_dms_coord` (GMS → decimal, negativo), `parse_numeric_value` (vírgula decimal), `parse_hour_decimal`.",
            "`prepare_measurements`: `param_slug` com “ mais ”/“ menos ” para S9; erro `Unidades incompatíveis` se um slug tiver mais de uma unidade padronizada.",
            "`build_features_coletas_wide`: erro `Medições duplicadas por ponto/data/hora/parâmetro`; `reprocess` agrupa arquivos pelo prefixo do nome (`CODIGO - 2010-2026.xlsx`).",
            "Arquivos ignorados: nomes iniciados por `~$`, `consolidado`, `cetesb_dados_brutos`; pasta `old files/` não é lida.",
        ],
        "perguntas": [
            ("O que acontece se um ponto vier em dois arquivos?", "Os períodos do mesmo ponto são processados juntos; se as coletas se sobrepuserem, a duplicidade interrompe a execução — a solução é remover a cópia, não agregar."),
        ],
        "transicao": "Com os brutos íntegros, a primeira decisão de tratamento é como lidar com valores censurados e unidades.",
    },
    # ------------------------------------------------------------------ 6
    {
        "titulo": "Tratamento: valores censurados e padronização de unidades",
        "tempo": "2 min",
        "conteudo": "Bloco de censura (5 tópicos) e bloco de unidades (3 tópicos); gráfico de rosca com 65,1 % exatas × 34,9 % censuradas; "
                    "caixa “por que não imputar LQ/2”.",
        "fala": [
            "Mais de um terço das medições — 34,9 % — são censuradas: o laboratório reporta “menor que o limite de quantificação”. O tratamento "
            "preserva, para cada medição, o valor original, o qualificador, a unidade original, o limite numérico e a unidade padronizada.",
            "A política padrão é usar apenas medições exatas em estatísticas, índices e modelos. “Menor que 0,05” não vira 0,025; “maior que 6” não "
            "vira 6. A substituição por uma fração do limite existe como opção explícita e exploratória, o censor-factor, mas não é usada no estudo "
            "THM nem nas tabelas publicadas. O resumo por parâmetro diz quantas medições existem, quantas entraram na estatística e quantas são "
            "censuradas para baixo ou para cima — a incerteza fica visível, não escondida dentro de uma média.",
            "Nas unidades, concentrações mássicas em nanograma, micrograma, miligrama e grama por litro são convertidas para miligrama por litro, "
            "com três exceções mantidas em micrograma: PFTHM, clorofila-a e feofitina-a. Condutividade em milisiemens é convertida para microsiemens. "
            "Unidades microbiológicas e ecotoxicológicas não são convertidas, e unidades desconhecidas são preservadas em vez de forçadas.",
            "A triagem CONAMA é a única que usa os intervalos censurados — e só quando permitem conclusão inequívoca: um “menor que 0,02” de fósforo "
            "contra um limite de 0,03 é claramente conforme; caso contrário, o resultado é nulo, isto é, indeterminado.",
        ],
        "estudo": [
            "Qualificadores: `=` (exato), `<`, `<=`, `>`, `>=`; símbolos ≤/≥ são normalizados. Campos na wide: `val_` (exato ou ajustado), `lim_` (limite numérico), `qual_`, `unid_`.",
            "Fatores em `prepare_measurements`: ng/L 1e-6, µg/L 1e-3, mg/L 1, g/L 1000 → mg/L; para os três parâmetros em µg/L o fator é multiplicado por 1000; mS/cm → µS/cm × 1000.",
            "`threshold_result` (triagem com intervalos): 0, 1 ou NaN; respeita limite mínimo (OD) e estrito (classe 4: OD > 2).",
            "`features_resumo_parametros`: `total_amostras`, `amostras_na_estatistica`, `qtd_abaixo_ld`, `qtd_acima_limite`, `metodo_censura`; desvio padrão NaN com n < 2.",
            "`--censor-factor` aceita [0, 1]; é registrado no manifesto; nunca altera brutos nem cria “observações” no estudo THM (`Doc/METODOLOGIA_E_VALIDACAO.md`).",
        ],
        "perguntas": [
            ("Usar só exatos não enviesa as médias para cima?", "Sim, as estatísticas descritivas de parâmetros muito censurados ficam condicionadas aos detectados — por isso o resumo publica n usado e % censurado, e o estudo THM usa PFTHM/COD, que raramente são censurados."),
            ("Por que não métodos de Kaplan–Meier/ROS para censura?", "Não foram implementados nesta versão; a prioridade foi não fabricar valores. É um aprimoramento possível, com método explícito no resumo."),
        ],
        "transicao": "Com medições tratadas, construímos a tabela analítica por coleta e as variáveis derivadas.",
    },
    # ------------------------------------------------------------------ 7
    {
        "titulo": "Transformações principais: tabela wide, variáveis derivadas e índices",
        "tempo": "2 min",
        "conteudo": "Sete tópicos: pivot wide (39.750 × 568), tempo, nitrogênio total, OD/defasagens, IET, IQA experimental, triagem CONAMA. "
                    "Gráfico de origem do nitrogênio total; tabela de regressões corrigidas (BILL02030 etc.).",
        "fala": [
            "A tabela longa é pivotada para uma tabela wide com uma linha por coleta e 568 colunas: valores, limites, qualificadores e unidades "
            "dos parâmetros, mais variáveis de tempo — ano, mês, trimestre, seno e cosseno do mês, período chuvoso de outubro a março e o indicador "
            "JFM de janeiro a março usado pelo IPT.",
            "O nitrogênio total ilustra a filosofia: a medição direta tem prioridade; quando não existe, soma-se Kjeldahl, nitrato e nitrito, mas somente "
            "se os três componentes estão medidos exatamente. Ausência não é zero. O resultado: 4.433 medidos, 13.519 somas completas e 21.798 "
            "indeterminados. O grande número de nulos é intencional. Um caso de regressão: no ponto BILL02030, em 14/01/2016, a versão anterior "
            "publicava 0,41 mg/L e o valor correto, medido, é 2,40.",
            "Derivamos também saturação teórica de oxigênio em função de temperatura e altitude, percentual de saturação e déficit, e defasagens, "
            "deltas e médias móveis de quatro coletas para oito parâmetros-chave por ponto.",
            "O índice de estado trófico segue Lamparelli, como a CETESB, com equações diferentes para rios e reservatórios, fósforo e clorofila em "
            "micrograma por litro, média dos componentes disponíveis e a contagem de componentes publicada. O IQA ficou restrito a uma versão "
            "experimental, porque as nove curvas oficiais não foram validadas contra exemplos da CETESB. A triagem CONAMA 357 avalia OD, DBO, "
            "turbidez, pH, fósforo por classe e ambiente e amônia dependente do pH — por amostra, com nulo significando indeterminado. "
            "Não é declaração de conformidade do corpo hídrico.",
        ],
        "estudo": [
            "Equações do IET (`Doc/METODOLOGIA_E_VALIDACAO.md`): rio IET(PT) = 10·(6 − (0,42 − 0,36·ln PT)/ln 2) − 20; reservatório IET(PT) = 10·(6 − (1,77 − 0,42·ln PT)/ln 2); análogas para clorofila. Classes: ≤47 ultraoligo, ≤52 oligo, ≤59 meso, ≤63 eu, ≤67 super, >67 hiper.",
            "Limites CONAMA por classe (OD mín. 6/5/4/>2; DBO 3/5/10; turbidez 40/100/100; pH 6–9; P total lêntico 0,02/0,03/0,05, intermediário 0,025/0,05/0,075, lótico 0,1/0,1/0,15; amônia por faixa de pH).",
            "`origem_nitrogenio_total` ∈ {Medido, Soma completa, Indeterminado}; diferenças negativas (Kjeldahl − amoniacal; ST − SDT) ficam NaN, não zero.",
            "Saturação de OD: fórmula de Benson–Krause (ln Cs em função de T em K) × fator de pressão (1 − 0,0001148·altitude).",
            "Regressões corrigidas (`Doc/RESULTADOS_VALIDACAO.md`): N total BILL02030 0,41→2,40; IET BILL02030 67,37 Hipereutrófico → 61,97 Eutrófico; 1.622 riscos zero indevidos → 0; condutividade padronizada; relações ANA > 15 km não publicadas.",
        ],
        "perguntas": [
            ("Por que 568 colunas?", "Além dos `val_` de todos os parâmetros numéricos, há `lim_`/`qual_`/`unid_` só dos parâmetros centrais, indicadores categóricos, variáveis de tempo, derivadas, IET, IQA experimental, triagem CONAMA e defasagens."),
            ("O IET com um componente só vale?", "É publicado, mas `iet_componentes_disponiveis` = 1 sinaliza que não é a avaliação com os dois componentes; o usuário decide."),
        ],
        "transicao": "Essas tabelas são publicadas, enriquecidas com a ANA e visualizadas em um mapa.",
    },
    # ------------------------------------------------------------------ 8
    {
        "titulo": "Integração ANA, publicação em SQL, mapa e verificação",
        "tempo": "1,5 min",
        "conteudo": "Seis tópicos (ANA, tabelas SQL, carga transacional, equivalência, mapa, verificação) e captura de tela do mapa com a camada "
                    "“PFTHM medido ou recalibrado”.",
        "fala": [
            "Para aproximar os mananciais do abastecimento, consultamos a API da ANA: 503 captações superficiais em São Paulo e 544 relações "
            "candidatas entre pontos da CETESB e ETAs, geradas por distância de até 15 quilômetros e semelhança de nome do manancial. "
            "Elas são hipóteses — o campo vinculo_confirmado é falso em todas — porque confirmar a conexão exigiria hidrografia, posição na rede "
            "de drenagem e dados do sistema de abastecimento.",
            "A publicação no Azure SQL carrega cada tabela em uma tabela temporária, confere integralmente linhas e valores contra o Parquet e só "
            "então faz a troca transacional, preservando a versão anterior em um schema de backup. As tabelas brutas, uma por ponto, não são tocadas.",
            "Validamos a equivalência entre o caminho local e o caminho SQL: diferença numérica máxima zero em todas as tabelas analíticas, e o cache "
            "do mapa, com 39.750 linhas e 129 colunas, é idêntico pelos dois caminhos.",
            "O mapa, em Flask e Leaflet, mostra por padrão o PFTHM medido ou, na ausência, o recalibrado da mesma coleta — 5.905 medidos, 8.292 "
            "estimados e 25.553 indeterminados. Cada snapshot por período escolhe uma única coleta real por ponto; não há preenchimento com valores "
            "de datas anteriores. As equações históricas do IPT ficam disponíveis apenas como comparação.",
            "Tudo coberto por 30 testes unitários, navegação real com Chromium e o verificar_conclusoes com 64 checagens.",
        ],
        "estudo": [
            "Tabelas SQL e linhas: `features_coletas_wide` 39.750; `features_resumo_parametros` 45.336; `estudo_thm_base` 39.750 (81 col.); `predicoes_risco_thm` 39.750 (50 col.); `ana_captacoes_etas_sp` 503; `relacao_cetesb_ana_etas` 544; `predicoes_pfthm_recalibradas` 39.750 × 23.",
            "`publicar_resultados_sql.py`: confere hashes do código e dos XLSX antes de publicar; rejeita relações ANA > 15 km ou com vínculo confirmado; `verify_sql` checa as regressões de BILL02030.",
            "`integrar_ana_etas.py`: `fetch_arcgis_layer` falha em erro HTTP, objeto de erro, paginação repetida ou incompleta; `build_cetesb_ana_relations` descarta candidatas > 15 km e pontua município igual (−1,5) e manancial semelhante (−3).",
            "Mapa: `app_mapa_sp.py` rejeita cache com versão antiga; `normalize_map_cache` garante mesmo esquema/ordem; API compacta com posições 26–31 para os campos recalibrados.",
            "Testes (`test_validacao.py`): 5 `RecalibrationTests`, 19 `PipelineTests`, 6 `ExtractionTests`; não acessam portal, ANA nem banco.",
        ],
        "perguntas": [
            ("Dá para dizer qual ETA recebe água de qual ponto?", "Não. As relações são candidatas por proximidade; confirmar exige outorga, hidrografia e dados operacionais (seção 4.4 do resumo)."),
            ("O mapa recalcula o modelo?", "Não. `modelo_pfthm_mapa.py` contém coeficientes congelados; a mesma função é usada no pipeline, no reprocessamento e na consulta SQL."),
        ],
        "transicao": "Agora a parte de modelagem — começando por avaliar o que o IPT propôs em 2012.",
    },
    # ------------------------------------------------------------------ 9
    {
        "titulo": "Equações históricas do IPT (2012): avaliação fora da amostra",
        "tempo": "2 min",
        "conteudo": "Tabela com as duas equações (ANOR02300 e ARPE02800, R² originais 81,5 % e 62,0 %); cinco tópicos de avaliação pós-2012; "
                    "gráfico de dispersão COD × PFTHM com as curvas das equações 1 e 2 e do quadrático recalibrado.",
        "fala": [
            "O relatório do IPT traz duas equações de PFTHM em função do COD, cada uma ajustada em um único ponto: em ANOR02300, uma reta com "
            "sazonalidade — 235 mais 15,9 vezes COD mais 282 em janeiro a março, com R² de 81,5 % no ajuste original; em ARPE02800, uma parábola "
            "— menos 1983 mais 669 vezes COD menos 43,3 vezes COD ao quadrado, com R² de 62 %.",
            "Nós as calculamos em todos os pontos com COD exato — 13.889 coletas em 502 pontos — rotulando como extrapolação experimental tudo o que "
            "está fora do ponto de origem. E as testamos com pares exatos COD–PFTHM da mesma coleta a partir de 2013, posteriores ao relatório.",
            "O resultado é desfavorável. Nos próprios pontos de origem, o R² é negativo: menos 0,169 para a equação 1 e menos 0,835 para a equação 2, "
            "com 9 previsões negativas em 54. R² negativo significa errar mais do que prever a média. Transferida aos demais pontos, a equação 1 "
            "tem R² de 0,039; a equação 2 colapsa, com 2.647 previsões negativas e RMSE acima de 21 mil microgramas por litro.",
            "O gráfico explica o colapso: a parábola da equação 2 só é positiva entre cerca de 4 e 11,5 mg/L de COD, e a maior parte das coletas "
            "tem COD entre 1 e 5. Negativos são rejeitados, não zerados, e ficam preservados em colunas brutas para auditoria.",
            "Os modelos logísticos de risco do IPT foram desativados: exigem UV254 medido, um IQA compatível e pares de água bruta e tratada que não "
            "existem na base. Na revisão, 1.622 casos em que probabilidade ausente havia sido codificada como risco zero foram eliminados.",
        ],
        "estudo": [
            "Fonte: RT IPT 125967-205, seção 3, tabela 1, linhas 1 e 2 (p. 13 do PDF). `DOC²` foi interpretado como COD² — interpretação explícita no código, não confirmada com a base original.",
            "`predict_pfthm_ipt` (`pipeline_cetesb.py`): exige COD exato ≥ 0; eq. 1 exige data (JFM); colunas `pfthm_modelo_{1,2}_ipt_bruto_ug_l` (inclusive negativos) e `_ipt_ug_l` (apenas ≥ 0); seleção operacional eq. 2 em ARPE02800 e eq. 1 nos demais, sem média nem troca após rejeição.",
            "Métricas (`avaliar_modelos_ipt.py`, corte 2013-01-01, métricas brutas): ANOR02300 n=16 MAE 99,94 RMSE 155,63 viés −34,51 R² −0,169; ARPE02800 n=54 MAE 287,62 RMSE 460,51 viés −226,42 R² −0,835; eq. 1 transferida n=4.753 R² 0,039; eq. 2 transferida n=4.715, 2.647 negativos, RMSE 21.435.",
            "Na carga atual: eq. 1 gera 13.889 estimativas utilizáveis; eq. 2 gera 6.482 em 465 pontos e rejeita 7.407 negativos; seleção histórica preenche 8.286 coletas sem PFTHM medido.",
            "Reta histórica PFTHM→THM mantida só como estimativa identificada (`thm_eta_estimado_reta_historica_ug_l`); `thm_eta_observado_ug_l` e probabilidades de risco nulos.",
        ],
        "perguntas": [
            ("Por que calcular as equações em pontos onde não valem?", "Pedido do usuário para comparação histórica; a saída é explicitamente rotulada como extrapolação experimental e nunca é usada como validada."),
            ("Filtrar os negativos não salva a equação 2?", "Não: mesmo entre as 45 estimativas aceitas em ARPE02800 o R² continua negativo (−0,379)."),
        ],
        "transicao": "Com as equações históricas reprovadas, partimos para a recalibração — começando pelo protocolo.",
    },
    # ------------------------------------------------------------------ 10
    {
        "titulo": "Treinamento I: dados e protocolo de partição (fixado antes do ajuste)",
        "tempo": "2 min",
        "conteudo": "Dados (5.597 pares, 113 pontos), regra de partição por hash e cortes temporais; matriz grupos × períodos com as seis partições; "
                    "tabela de coletas/pontos por etapa; caixa de controles contra vazamento.",
        "fala": [
            "A recalibração usa 5.597 pares exatos de COD e PFTHM medidos na mesma coleta, em 113 pontos. O alvo é exclusivamente o PFTHM observado "
            "— nunca o PFTHM preenchido nem previsões anteriores — e nenhum outlier foi removido.",
            "O protocolo foi fixado antes de qualquer ajuste. Os pontos são divididos em cinco grupos pelo SHA-256 do código com um prefixo fixo, "
            "módulo 5. Isso é determinístico, reproduzível e não usa valores de COD nem de PFTHM. O grupo 0 é reservado inteiro para o teste espacial; "
            "o grupo 1 é a validação espacial; os grupos 2 a 4 são desenvolvimento. Sobre o desenvolvimento aplicamos cortes temporais: treino até 2020, "
            "validação temporal em 2021 e 2022, teste temporal de 2023 em diante.",
            "A matriz mostra as partições. Treino inicial: 2.214 coletas em 64 pontos. Validação temporal: 451 coletas. Validação espacial: 657 coletas "
            "em 17 pontos. Teste temporal: 1.105 coletas de 2023 a 2026 nos grupos 1 a 4. Teste espacial: 1.170 coletas de 24 pontos inteiros, em todos "
            "os anos. Os dois testes são disjuntos e nunca participam de ajuste ou seleção.",
            "O tracejado marca o ajuste final: depois de escolher a estrutura, os coeficientes são reestimados em treino mais validações — 3.322 coletas "
            "em 82 pontos, até 2022. Não há reajuste com a totalidade dos dados. E um teste automatizado garante o bloqueio de vazamento: perturbar "
            "os alvos dos conjuntos de teste não altera coeficientes nem a seleção.",
        ],
        "estudo": [
            "`point_group(code) = int(sha256('pfthm-recal-v1:' + code)[:8], 16) % 5`; `split_masks`: treino = grupo ≥ 2 & < 2021; validação temporal = grupo ≥ 2 & 2021–2022; validação espacial = grupo 1 & < 2023; ajuste final = grupo ≠ 0 & < 2023; teste espacial = grupo 0 (todos os anos); teste temporal = grupo ≠ 0 & ≥ 2023.",
            "`prepare` exige coletas únicas e define `par_exato` (COD finito ≥ 0, data válida, PFTHM finito ≥ 0). `calibrate` falha se alguma partição tiver < 10 coletas.",
            "Números das partições: 2.214/64 · 451/61 · 657/17 · 3.322/82 · 1.105/81 · 1.170/24 (`modelos_e_avaliacao.json` → `particoes`).",
            "Pontos novos após 2022 aparecem no teste temporal (`selecionado_pontos_novos`: n=34, R² 0,33); no teste espacial todos os 24 pontos são “novos” por construção.",
            "Teste de vazamento: `RecalibrationTests.test_recalibration_reserved_targets_cannot_change_fits_or_selection`.",
        ],
        "perguntas": [
            ("Por que partição por hash e não aleatória?", "Determinismo e auditabilidade: qualquer pessoa reproduz a mesma divisão sem semente, e a regra não pode ser ajustada olhando os dados."),
            ("Por que separar validação espacial e temporal?", "São dois eixos de generalização distintos — pontos nunca vistos e anos futuros. O critério de seleção dá o mesmo peso aos dois."),
        ],
        "transicao": "Definidas as partições, comparamos três estruturas de modelo.",
    },
    # ------------------------------------------------------------------ 11
    {
        "titulo": "Treinamento II: estruturas candidatas, ajuste por OLS e seleção",
        "tempo": "2 min",
        "conteudo": "Candidatos (linear + JFM, quadrático, misto com ridge nos interceptos por ponto), método OLS com COD padronizado, referências, "
                    "critério de seleção e reajuste final; gráfico do critério por candidato; caixas com o modelo selecionado e os demais coeficientes.",
        "fala": [
            "As candidatas são as formas funcionais das equações do IPT, com coeficientes reestimados, mais uma alternativa hierárquica. "
            "Primeira: linear com sazonalidade, a mais b vezes COD mais c vezes JFM. Segunda: quadrática em COD. Terceira: a estrutura linear com um "
            "intercepto por ponto, penalizado por ridge com lambda entre 1 e 1.000 — os coeficientes globais não são penalizados e um ponto nunca visto "
            "recebe efeito zero.",
            "O ajuste é mínimos quadrados ordinários, resolvido por decomposição SVD no numpy. Por condicionamento numérico, o COD é centralizado e "
            "escalado antes de montar a matriz — COD e COD ao quadrado em escala bruta ficam quase colineares. O ajuste em z é matematicamente o mesmo "
            "ajuste em COD, e os coeficientes são reconvertidos por substituição algébrica para a escala original.",
            "A seleção usa a média aritmética dos RMSE brutos nas validações temporal e espacial. O quadrático venceu com 164,29 microgramas por litro, "
            "contra 166,29 do melhor misto, com lambda 10, e 173,92 do linear. A média do treino, como referência, dá 194,30. As equações históricas "
            "do IPT entram apenas como baselines nos testes, não concorrem à seleção.",
            "Escolhido o quadrático, os coeficientes finais vêm do reajuste em treino mais validações: PFTHM igual a 152,95 mais 45,81 vezes COD menos "
            "0,2807 vezes COD ao quadrado, válido para COD entre 1 e 159 mg/L, que é a faixa observada no ajuste e define o domínio de aceitação. "
            "Comparado à equação 2 original, o termo quadrático é cerca de 150 vezes menor em módulo — a curva deixa de despencar para valores negativos.",
        ],
        "estudo": [
            "`design`: colunas [1, z, z² ou JFM, (+ indicadores por ponto no misto)]; `fit_model`: `np.linalg.lstsq(matrix, target, rcond=None)`; no misto acrescenta linhas √λ·I para os interceptos (ridge só nos efeitos locais).",
            "Reconversão (`Doc/RECALIBRACAO_EQUACAO2_IPT.md`): intercepto = β0 − β1·m/s + β2·m²/s²; coef. COD = β1/s − 2·β2·m/s²; coef. COD² = β2/s², com m = `centro_cod` (4,0207) e s = `escala_cod` (3,4722) do ajuste final.",
            "Coeficientes padronizados congelados em `modelo_pfthm_mapa.py`: [332,598; 151,223; −3,384]; em unidades originais: 152,945813; 45,810177; −0,280725389.",
            "Critério de validação (`validacao` no JSON): modelo2 179,47 (temporal) / 149,11 (espacial) → 164,29; misto λ=10 169,07 / 163,52 → 166,29; modelo1 185,86 / 161,97 → 173,92; média do treino 208,48 / 180,12.",
            "Vértice da parábola recalibrada em COD ≈ 81,6 mg/L; em COD = 159 a previsão ainda é positiva (~340 µg/L). Nenhuma observação excluída por erro.",
        ],
        "perguntas": [
            ("Por que não regularizar os coeficientes globais?", "Com 3 parâmetros globais e milhares de observações não há risco de sobreajuste; a penalização só faz sentido nos 64 interceptos locais do misto."),
            ("A diferença 164 × 166 × 174 é significativa?", "Não foi testada formalmente; a seleção é operacional. O ganho relevante aparece nos testes reservados, consistente nos dois eixos."),
            ("Por que o misto perdeu se tem mais parâmetros?", "Porque a validação espacial é em pontos novos, onde o efeito local é zero — o misto se reduz ao linear e perde a vantagem do termo quadrático."),
        ],
        "transicao": "Resta ver como o modelo escolhido se comporta nos conjuntos que nunca participaram de nada.",
    },
    # ------------------------------------------------------------------ 12
    {
        "titulo": "Resultados nos conjuntos de teste reservados",
        "tempo": "2 min",
        "conteudo": "Gráfico de RMSE e R² por modelo nos testes temporal e espacial; tabela com MAE/RMSE/R²/viés; caixa de leitura; "
                    "nota sobre a tabela publicada (39.750 × 23, 13.888 previsões em 502 pontos).",
        "fala": [
            "Nos testes reservados o quadrático recalibrado é o melhor nos dois eixos. No teste temporal, 2023 a 2026, MAE de 120,69, RMSE de 188,09 e "
            "R² de 0,288. No teste espacial, 24 pontos jamais vistos, MAE de 131,84, RMSE de 204,25 e R² de 0,290. Para comparar, a equação 1 do IPT "
            "fica em R² de 0,036 e 0,053, e a média do ajuste em R² negativo. A equação 2 do IPT está fora da escala: RMSE de 675 no temporal e de "
            "quase 32 mil no espacial.",
            "O viés do modelo selecionado é de menos 22 microgramas por litro no temporal e menos 23 no espacial — ele subestima ligeiramente. "
            "E essas são métricas brutas, sem filtrar negativos nem extrapolações.",
            "A leitura honesta: o ganho sobre as equações históricas é consistente, mas o modelo explica cerca de 29 % da variância, e o erro típico, "
            "de 188 a 204 microgramas por litro, é da mesma ordem da distância entre a mediana observada, 294, e o limiar de 400. Isso define o uso: "
            "triagem e priorização de monitoramento, não classificação de coletas individuais.",
            "A recalibração foi publicada em uma tabela separada, predicoes_pfthm_recalibradas, com 39.750 coletas e 23 colunas, sem alterar as tabelas "
            "históricas. Há 13.888 previsões utilizáveis em 502 pontos; o status de cada linha distingue insumo indisponível, resultado inválido, fora "
            "do domínio de COD e previsão experimental, e cada linha registra a partição do ponto e seu papel na avaliação. Uma única observação do "
            "teste espacial excede a faixa de COD do ajuste; sem ela o RMSE espacial é 204,22.",
        ],
        "estudo": [
            "Tabela completa (`Doc/RESUMO_ARTIGO.md` 3.5): temporal — média 150,70/225,01/−0,019; IPT1 153,75/218,85/0,036; IPT2 474,93/675,31/−8,183; linear 135,06/204,81/0,155; misto 122,08/194,02/0,242; quadrático 120,69/188,09/0,288. Espacial — média 168,22/244,43/−0,017; IPT1 161,69/235,86/0,053; IPT2 1.578,27/31.767,87/−17.184,853; linear 148,32/229,23/0,105; misto 150,40/228,18/0,113; quadrático 131,84/204,25/0,290.",
            "Vieses do quadrático: −22,03 (temporal) e −23,21 (espacial). Pontos novos no temporal (n=34): R² 0,33; pontos conhecidos (n=1.071): R² 0,286.",
            "Colunas da tabela publicada: `pfthm_recalibrado_ug_l` (aceita: finita, ≥ 0, COD em [1, 159]), `pfthm_recalibrado_bruto_ug_l`, `status_predicao`, `grupo_particao_ponto`, `etapa_selecao`, `papel_avaliacao_final`, `usado_ajuste_final_bin`, `ponto_no_ajuste_bin`, `fora_faixa_cod_ajuste_bin`, `versao_modelo`, `versao_dados_origem`.",
            "Contagens de status: 25.861 sem COD/data; 8.125 experimentais em pontos sem observações no ajuste; 5.763 em pontos com observações; 1 fora da faixa.",
            "Publicação via `recalibrar_pfthm.py --publicar-sql`: schema temporário, conferência integral antes e depois da troca (diferença máxima 0), backup da versão anterior, permissões reaplicadas; recibo em `publicacao_sql.json`.",
        ],
        "perguntas": [
            ("R² de 0,29 é bom?", "É modesto em termos absolutos, mas é o primeiro resultado positivo e consistente fora da amostra; as equações de 2012 davam R² ≤ 0,05 ou negativo. O uso recomendado é triagem."),
            ("As previsões substituem as medições?", "Não. As previsões são mantidas mesmo onde há PFTHM medido, para comparação; no mapa a medição da mesma coleta tem prioridade."),
        ],
        "transicao": "Modelo à parte, o que a distribuição do PFTHM medido diz sobre os mananciais?",
    },
    # ------------------------------------------------------------------ 13
    {
        "titulo": "O que os dados mostram: distribuição do PFTHM observado (2010–2026)",
        "tempo": "2 min",
        "conteudo": "Histograma do PFTHM exato com mediana (294), 400 e 461 µg/L; medianas anuais observadas × previsões recalibradas; "
                    "quatro tópicos com percentis, frações acima dos limiares, pontos com mediana > 400 e tendência anual.",
        "fala": [
            "São 5.905 medições exatas de PFTHM em 120 pontos. A mediana é 294 microgramas por litro; o percentil 75 é 428, o 90 é 588, o 95 é 703, "
            "o 99 é 1.060 e o máximo, 2.650. Quase todas — 95,9 % — estão acima de 100; um terço, 33,4 %, acima de 373, que pela reta histórica "
            "corresponde a THM de 80; 28,8 % acima do proxy histórico de 400; e 20,9 % acima de 461, que corresponde a THM de 100.",
            "Entre os 98 pontos com pelo menos 20 medições, 14 têm mediana acima de 400. Os maiores: RGDE02030 com 637, AVEC02800 com 570, "
            "PCAB02220 com 548, TIET02090 com 505, SORO02300 com 479 — e nesses dez pontos de maior mediana, de 58 a 81 % das amostras excedem 400. "
            "Vários desses códigos correspondem a reservatórios e rios usados para abastecimento público na Região Metropolitana e no interior, "
            "mas lembrando: o vínculo manancial–ETA não foi confirmado na base.",
            "No tempo, a mediana anual subiu de 215 a 253 entre 2010 e 2014 para 308 a 383 entre 2018 e 2026, com exceção de 2024, em 280. "
            "Essa tendência não foi submetida a teste estatístico formal — tratamos como hipótese. As previsões recalibradas, que estendem a leitura "
            "a 502 pontos sem PFTHM medido, mostram o mesmo quadro: mediana 332 e 24,7 % acima de 400, com a incerteza individual já discutida.",
        ],
        "estudo": [
            "Todos os números desta seção são checados por `verificar_conclusoes.py` (seção 4.1): n=5.905, 120 pontos, mediana 294, P75/P90/P95/P99 = 428/588/703/1.060, máx. 2.650, frações 95,9/33,4/28,8/20,9 %, 98 pontos com n ≥ 20, 14 com mediana > 400.",
            "Os dez pontos de maior mediana: RGDE02030 637, AVEC02800 570, PCAB02220 548, TIET02090 505, SORO02300 479, BMIR02800 477, COGR00900 438, JNDI00500 429, CASC02050 422, GUAR00900 418 (58–81 % > 400). O 11º, PEBA00900, tem 54 % (errata do tutorial).",
            "Medianas anuais: 2010 215 · 2011 253 · 2012 238 · 2013 250 · 2014 236 · 2015 329 · 2016 285 · 2017 309 · 2018 315 · 2019 316 · 2020 383 · 2021 312 · 2022 320 · 2023 314 · 2024 280 · 2025 352 · 2026 308.",
            "Previsões recalibradas utilizáveis: 13.888, mediana ≈ 332, P75 ≈ 398, 24,7 % > 400.",
            "Limiares: 400 (proxy IPT, só sobre medição), 373,334 e 461,334 (inversa da reta histórica para THM 80 e 100) — estimativas, não potabilidade.",
        ],
        "perguntas": [
            ("A tendência de alta é real?", "Os dados mostram medianas anuais maiores desde 2015, mas não aplicamos Mann-Kendall sazonal nem controlamos a composição dos pontos amostrados por ano. É hipótese, não conclusão."),
            ("Por que a mediana das previsões é mais plana que a das medições?", "O modelo usa só COD e explica ~29 % da variância: previsões regridem à média. A comparação é entre conjuntos de pontos diferentes (120 medidos × 502 previstos)."),
        ],
        "transicao": "Fechando: o que podemos e o que não podemos afirmar.",
    },
    # ------------------------------------------------------------------ 14
    {
        "titulo": "Conclusões, limitações e próximos passos",
        "tempo": "2 min",
        "conteudo": "Três colunas: sustentado pelos dados (pressão de precursores; COD insuficiente), não sustentado (risco ao consumidor, por três razões) "
                    "e próximos passos (THM tratado, vínculo por outorga, UV254/SUVA e brometo, teste de tendência, IQA oficial). Faixa com a sequência de reprodução.",
        "fala": [
            "Duas conclusões são sustentadas pelos dados. Primeira: há pressão elevada e disseminada de precursores de trialometanos na água bruta — "
            "cerca de 29 % das amostras acima de 400 microgramas por litro, 14 mananciais em que isso é a mediana e medianas anuais mais altas desde 2015. "
            "É um fator de risco a montante da desinfecção.",
            "Segunda: o COD isolado é preditor insuficiente de PFTHM. As equações históricas não generalizaram; o modelo recalibrado reduz o erro, mas "
            "explica cerca de 29 % da variância. A superioridade do termo quadrático e a saturação em COD alto sugerem que a composição da matéria "
            "orgânica — aromaticidade medida por UV254 e SUVA, origem algal ou terrestre, brometo — pesa mais do que a quantidade. O uso correto do "
            "modelo é triagem e priorização de monitoramento.",
            "O que não é sustentado: risco à saúde do consumidor. PFTHM é um ensaio de potencial, não THM na água distribuída; não há nenhuma medição "
            "de THM na saída de ETA na base; e a conversão PFTHM para THM é uma reta de 2012, de um único sistema, não recalibrada, além de o vínculo "
            "manancial–ETA não estar confirmado. A formulação defensável é: os mananciais apresentam potencial frequentemente compatível com excedência "
            "do padrão de 100 microgramas por litro caso o tratamento não remova precursores adequadamente. Não concluímos que a água distribuída exceda o padrão.",
            "Próximos passos: séries de THM em água tratada do SISAGUA e das concessionárias, pareadas com o PFTHM do manancial; confirmação do vínculo "
            "por outorga e dados operacionais; UV254, SUVA, brometo, pH, temperatura e dose de cloro como preditores de THM efetivo; teste formal de tendência "
            "e análise de sazonalidade ligada a florações; e o IQA oficial validado.",
            "Tudo o que mostrei se reproduz com quatro comandos, sem acesso a banco: reprocessar, avaliar as equações históricas, recalibrar e verificar — "
            "esperando 64 de 64 verificações. Obrigado; fico à disposição para perguntas.",
        ],
        "estudo": [
            "Seções 4.2–4.4 do `Doc/RESUMO_ARTIGO.md`: duas conclusões sustentadas, uma não sustentada (três razões), quatro requisitos para avaliação de risco.",
            "Reprodução (`Doc/TUTORIAL_REPRODUCAO.md`): Python 3.11.5 + `requirements.txt` → `python -m unittest test_validacao -v` (30 testes) → `python reprocessar_local.py --workers 4` → `python avaliar_modelos_ipt.py` → `python recalibrar_pfthm.py` → `python verificar_conclusoes.py` (64/64). Publicação opcional com `.env` e `--publicar-sql`.",
            "Com dados reextraídos, esperar: modelo2 ainda selecionado, R² de teste ≈ 0,3, RMSE 190–210, fração > 400 em ~25–35 %, equações IPT com R² ≤ 0,05 fora do ajuste.",
            "Não entregues/limitações: probabilidade de risco de THM (nula), IQA oficial, confirmação de vínculos ANA, teste de tendência, recalibração da reta PFTHM→THM, significância entre candidatos.",
            "Tabela de resolução de problemas (seção 11 do tutorial): duplicidades, versão incompatível da base, console cp1252, cache antigo do mapa.",
        ],
        "perguntas": [
            ("Qual é a mensagem para um gestor de saneamento?", "Priorizar monitoramento e remoção de precursores nos mananciais com PFTHM mediano > 400 µg/L e cruzar com THM medido na ETA; o modelo recalibrado ajuda a triar pontos sem PFTHM medido, com COD."),
            ("O modelo pode ser usado para regulação?", "Não. É experimental, com R² ≈ 0,29 e sem validação regulatória; a tabela e o mapa rotulam todas as previsões como experimentais."),
            ("Quanto custaria fechar a lacuna THM?", "Depende do acesso a séries de THM tratado (SISAGUA) e outorgas; o pipeline já está preparado para parear por ponto e data."),
        ],
        "transicao": "",
    },
]
