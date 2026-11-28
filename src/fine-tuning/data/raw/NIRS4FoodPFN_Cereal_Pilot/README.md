# NIRS4FoodPFN — pacote piloto de cereais e farinhas

Este pacote contém 8 bases, 9 fontes espectrais, exportações completas e recortes 950–1650 nm, tarefas e metadados por amostra.

## Organização

- `metadata/NIRS4FoodPFN_cereal_tasks_metadata.xlsx`: visão geral, definições das tarefas, distribuição e rótulo de classe por amostra, valores de regressão, janela de canais e uma aba detalhada por base.
- `metadata/task_definitions.csv`: catálogo legível por máquina de tarefas e status.
- `metadata/class_labels_by_sample.csv`: rótulos categóricos em formato longo, ligados por `dataset_id + source_id + sample_id`.
- `metadata/regression_targets_by_sample.csv`: targets numéricos e valores reportados/censurados de DON.
- `datasets/<dataset_id>/samples.csv`: metadados e targets por amostra.
- `datasets/<dataset_id>/sources/<source_id>_full.csv`: todos os canais disponíveis na matriz canônica.
- `datasets/<dataset_id>/sources/<source_id>_950_1650nm.csv`: canais dentro da janela comum; sem interpolação.
- `tasks/<task_id>/data_950_1650nm.csv`: dados prontos para uma tarefa, com IDs e coluna de rótulo/valor alvo.
- `provenance/originals/`: arquivos originais locais usados na organização.

## Recorte espectral

A janela de análise comum é **950–1650 nm inclusive**. Foram selecionados canais medidos dentro dessa janela. Nenhum canal foi interpolado. As grades ficam distintas: Grainit 351 canais, Perten 141, DON 1401 e sêmolas 198. As sêmolas começam no primeiro canal disponível dentro da janela (aprox. 953.2645 nm) e terminam no último (aprox. 1649.2105 nm).

## Definição de tarefas

Targets numéricos disponíveis foram preservados para regressão. Metadados categóricos (país, ano, variedade, equipamento) estão marcados como candidatos de classificação, não como propriedades químicas. `grain_species` e `semolina_brand` derivam do domínio/aba de origem. `sample_preparation` distingue trigo intacto e moído; é um diagnóstico de preparo. Nenhum target numérico foi convertido em classes porque não há limiares definidos.

## Correspondência e limitações

As duas fontes do trigo DON têm os mesmos 408 `sample_id`; não contam como 816 amostras independentes. Use split agrupado por `sample_id`. O DON tem 30 resultados censurados; os valores numéricos censurados permanecem ausentes e os textos/flags foram preservados. Grainit/Perten não têm unidades dos targets confirmadas e o processamento está desconhecido. Equipamento ausente nas bases de sêmola e trigo DON. Variedade está `Unknown` em algumas bases; essas tarefas constantes foram excluídas.

## Direitos de uso

É um pacote interno. Os metadados das fontes Grainit/Perten indicam licença/direito de redistribuição pendentes. Verifique licenças individuais antes de compartilhar fora do projeto.
