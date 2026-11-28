# Prompt 1: criar as tarefas do benchmark, junto comigo

## Contexto
TCC em Ciência da Computação com meta de paper no IJCNN: "Aprendizado Fundacional para Espectroscopia no Infravermelho", aplicado a cereais. Vou avaliar o ajuste fino do TabPFN-3.5 em leave-one-base-out. Quero criar as tarefas a partir de `src/fine-tuning/data/raw/NIRS4FoodPFN_Cereal_Pilot/`, e quero decidir com você como isso vai ser implementado.

## O que está decidido (o quê)
O conteúdo das tarefas está nos documentos de `tcc/entregas/metodologia/`. Eles são a fonte da verdade sobre quais tarefas existem, quais alvos, transformações, exclusões e grupos:
- `resumo-criterios-tarefas.md` (bases, tarefas, critérios, cuidados no split, esquema de avaliação, ações 0 a 7)
- `decisoes-don.md`
- `decisoes-grainit-perten.md`

O `README.md` do pacote em `raw/` explica o formato dos dados de origem.

## O que está em aberto (o como)
A implementação não está decidida, e eu quero participar dela: onde e em que formato as tarefas ficam, como se organizam, que metadados acompanham cada uma, como o código se estrutura e como verificamos o resultado.

## Como quero trabalhar
1. **Leia primeiro e me mostre o que entendeu.** Leia os três documentos e explore o raw (colunas, IDs, faixas, grades de comprimento de onda, faltantes). Me devolva um resumo curto do que cada tarefa exige e de tudo o que você encontrou no raw que não bate com os documentos ou que eles não cobrem.
2. **Proponha antes de escrever código.** Para cada decisão de implementação, me dê 2 ou 3 opções com prós e contras e diga qual recomenda e por quê. Uma decisão por vez, ou poucas agrupadas, e espere a minha resposta.
3. **Implemente em etapas pequenas**, uma tarefa ou um componente por vez, me mostrando o resultado e a verificação antes de seguir.
4. **Registre as decisões** que tomarmos num arquivo à parte (proponha onde), com a data e o motivo, para eu levar depois para o texto.

## Limites (não negociáveis)
- Não altere `raw/` nem os documentos de metodologia. Se achar que um documento está errado ou incompleto, me diga; eu edito.
- Não invente valores, unidades, classes ou regras. Tudo deve vir dos documentos ou do raw, com a origem citada (arquivo e seção ou coluna).
- Se os documentos não definirem algo, não decida por mim: traga a pergunta.
- Não treine modelos, não calcule folds e não rode N3/S3 nem PLS (ações 4 e 5) nesta etapa.

## Pontos que já sei que vamos ter que discutir
Pode trazer outros. Estes saíram da minha leitura dos documentos:
- Faixa espectral (950–1650 nm × completa) e como tratar grades de comprimento de onda diferentes entre instrumentos (ex.: 5 nm na Perten, 0,5 nm no DON).
- Como representar as variantes de sensibilidade do DON (censurados = 3,9; censurados excluídos) e a análise do DON dentro do ano.
- Se há repetições nas bases Grainit/Perten (IDs duplicados, espectros idênticos) e qual é o grupo nelas.
- Amostras do Grainit sem umidade, que impedem a conversão para base seca.
- Se `Canadian Hard R` aparece no Trigo Perten de Espanha 2007.
- Quais tarefas de generalização (ação 6) dá para definir sem ambiguidade.

## Verificação
Antes de considerar uma tarefa pronta, quero ver as contagens comparadas com as dos documentos (ex.: fibra 60/600/600 em 63 blocos; duro × comum 22/35; DON 404 amostras, 120 ≥ 1000 e 29 censurados; `ref_type` 41/45 e 307/103). Também quero algumas linhas da proteína harmonizada recalculadas à mão e a prova de que o raw não mudou (hashes contra `SHA256SUMS.csv`). Proponha como fazer o resto da verificação.

Seja conciso e não faça perguntas que não mudem a implementação.
