[![Integracao painel escolar](https://github.com/sammerk23/PAEP-Caucaia/actions/workflows/build.yml/badge.svg)](https://github.com/sammerk23/PAEP-Caucaia/actions/workflows/build.yml)
# PAEP-Caucaia
Repositório para a cadeira de projeto integrado do curso de ADS da UFCA.

## Nosso Projeto
O nosso projeto, com o tema _Painel de Acompanhamento Escolar para Pais/Responsáveis_, busca facilitar e aproximar as trocas e interações entre a escola e os responsáveis, para assim promover um ambiente de valorização e acompanhamento da rotina escolar dos alunos pela família.

## Proposta de Solução
A ideia inicial do projeto é desenvolver uma plataforma digital de acompanhamento escolar que promova maior integração entre pais, alunos e escola. O produto será um sistema web, no qual serão oferecidas funcionalidades como consulta de notas, frequência, calendário de eventos, comunicados da escola e relatórios de desempenho. Além disso, permitirá o envio de notificações para manter os responsáveis sempre informados. Dessa forma, a solução ajudará o público-alvo ao facilitar o acesso às informações escolares, engajar os pais de maneira ativa e contínua na vida acadêmica dos alunos e fortalecer a parceria com a instituição, contribuindo para reduzir a evasão escolar e melhorar o aprendizado.

## Principais Funcionalidades
- Consulta de Notas
- Frequência do aluno
- Calendário de eventos escolares
- Visualização de comunicados da escola
- Relatórios de desempenho do aluno
- Consultar Tarefas e Trabalhos

## Possíveis usos da nossa solução
O sistema de Acompanhamento escolar para pais e responsáveis pode auxiliar escolas e outras entidades educacionais a manter um diálogo aberto com a comunidade de pais/responsáveis e facilitar a troca e acompanhamento de informações relevantes de maneira assíncrona.

### Justificativas (porquê implementar)

- __Transparência e confiança__: 
Um painel de acompanhamento escolar pode facilitar a troca de informações e promover maior transparência sobre o desempenho do aluno, diminuindo a distância entre a família e a escola.

### Contextos de Uso

- __Monitoramento do desempenho__: 
Através do painel, pais e responsáveis ficam melhor informados e capacitados para identificar baixo desempenho do aluno em certas matérias, podendo assim intervir para facilitar uma recuperação do aluno antes do fim do ano letivo.

- __Facilitação da comunicação__: 
Através do painel de acompanhamento escolar, os pais podem centralizar e contribuir para uma comunicação direta com a escola.

## API REST

A API é feita em **Flask** e documentada com **OpenAPI 3 + Swagger UI**. Os dados ficam em memória (seguem os campos de `banco de dados/tabelas.sql`) e são reiniciados quando o servidor reinicia.

### Como executar
```bash
pip install -r requirements.txt
python run.py            # servidor em http://127.0.0.1:5000
```

### Documentação interativa
- Swagger UI: http://127.0.0.1:5000/api/docs (permite testar cada rota pelo navegador)
- Especificação OpenAPI (JSON): http://127.0.0.1:5000/api/openapi.json

### Rotas
| Método | Rota | Função |
|---|---|---|
| GET | `/api/alunos` | Lista alunos (filtro opcional `?id_turma=`) |
| POST | `/api/alunos` | Cadastra aluno |
| GET | `/api/alunos/{id}` | Busca aluno |
| PUT | `/api/alunos/{id}` | Atualiza aluno |
| DELETE | `/api/alunos/{id}` | Remove aluno e suas notas |
| GET / POST | `/api/disciplinas` | Lista / cadastra disciplinas |
| POST | `/api/notas` | Lança nota (0 a 10, bimestre 1 a 4) |
| GET | `/api/alunos/{id}/boletim` | Notas e média por disciplina |
| GET / POST | `/api/eventos` | Lista (ordenado por data) / cria eventos do calendário |
| DELETE | `/api/eventos/{id}` | Remove evento |

Erros retornam JSON `{"erro": "mensagem"}` com os códigos 400 (dados inválidos), 404 (não encontrado) ou 409 (duplicado).

### Exemplos de uso
```bash
# Cadastrar aluno
curl -X POST http://127.0.0.1:5000/api/alunos -H "Content-Type: application/json" \
  -d '{"nome":"Maria Silva","email":"maria@escola.com","matricula":20260001,"data_nascimento":"2012-05-14"}'
```
Resposta `201`:
```json
{"id_aluno":1,"nome":"Maria Silva","email":"maria@escola.com","matricula":20260001,"data_nascimento":"2012-05-14","id_turma":null}
```
```bash
# Cadastrar disciplina e lançar nota
curl -X POST http://127.0.0.1:5000/api/disciplinas -H "Content-Type: application/json" \
  -d '{"nome":"Matemática","codigo":"MAT01","carga_horaria":80}'
curl -X POST http://127.0.0.1:5000/api/notas -H "Content-Type: application/json" \
  -d '{"id_aluno":1,"id_disciplina":1,"valor":8.5,"bimestre":1}'

# Consultar boletim
curl http://127.0.0.1:5000/api/alunos/1/boletim
```
Resposta `200`:
```json
{"aluno":"Maria Silva","boletim":[{"disciplina":"Matemática","notas":[{"bimestre":1,"valor":8.5}],"media":8.5}]}
```
Erro (`404`): `{"erro":"Aluno não encontrado"}`

### Como testar
```bash
python -m pytest -q tests
```
Os testes também rodam automaticamente no GitHub Actions a cada push.

## Possíveis usos da nossa API

Por seguir o padrão RESTful com respostas em JSON e documentação interativa via OpenAPI 3 e Swagger UI, nossa API permite que diferentes aplicações consumam e alimentem dados escolares sem depender exclusivamente da interface web principal. Na prática, essa integração resolve problemas reais tanto para famílias quanto para instituições e negócios da área educacional:

* **Escolas particulares de pequeno e médio porte ou cursos preparatórios:** Instituições locais que controlam boletins em planilhas isoladas ou enviam avisos manualmente em grupos de mensagens, gerando retrabalho e até falhas de comunicação. Ao integrar a secretaria à API, a escola pode cadastrar alunos e turmas, registrar disciplinas e lançar notas bimestrais em um único fluxo, disponibilizando o boletim com cálculo automático de médias e o calendário institucional com apenas um software.
* **Automação de atendimento e alertas para pais e responsáveis (pessoas físicas):** Pais com rotina de trabalho intensa ou acesso limitado a navegadores podem receber informações acadêmicas diretamente no celular. Um chatbot de WhatsApp ou Telegram, por exemplo, pode consultar periodicamente o endpoint `GET /api/alunos/{id}/boletim` e `GET /api/eventos` para notificar automaticamente os responsáveis sempre que uma nova nota for lançada, quando a média bimestral ficar abaixo do esperado ou às vésperas de reuniões e avaliações escolares.

## Importância do projeto físico de banco de dados
O projeto físico de banco de dados se refere à etapa de implantação do modelo lógico em um SGDB (Sistema de Gerenciamento de Banco de Dados) específico. É a etapa em que construímos a estrutura que ficará responsável pelo armazenamento e gerenciamento dos dados do projeto.

### Por que um estudante de programação deve aprender sobre projetos físicos de banco de dados?
A construção e implementação de um projeto físico de banco de dados é uma etapa fundamental da maioria dos projetos de sistemas. Sendo indispensável para o bom desempenho e a capacidade de entrega de uma solução funcional para o problema que o sistema visa solucionar.

Dessa forma, se torna extremamente importante que alguém que está aprendendo a programar entenda como funciona e como implementar um projeto físico de banco de dados. Pois além de ajudar a entender como o sistema funciona melhor, ele ajuda a construir sistemas mais enxutos e escaláveis. Além de permitir que o projeto armazene e recupere dados de forma mais organizada, escalável e permanente. 

## Wireframes e Interface Humano Computador
Os wireframes são ferramentas de prototipação rápida de interfaces. Essas ferramentas podem ser de alta ou baixa fidelidade. Servindo como esboços ou rascunhos das telas e interfaces finais.

A ideia do wireframe é reduzir o tempo de ideação e criação de interfaces. Isso é realizado ao permitir que ideias de interfaces possam ser testadas rapidamente antes de serem criadas as versões finais. Assim, podendo testar diferentes designs em um curto tempo, poupando assim esforço e diminuindo os custos de retrabalho.

### IHC e Design Centrado no Usuário
A criação de wireframes, assim como de interfaces finais, deve seguir regras e melhores práticas. Com o objetivo de assim proporcionar uma experiência mais satisfatória para o usuário final.

O estudo dessas regras e boas práticas é representado pela disciplina de Interface Humano-Computador (IHC). Sendo assim, a IHC tem como foco não apenas a excelência técnica, mas também a experiência do usuário.

Isso se dá porque a criação de designs focados no usuário permite um melhor uso do sistema, consequentemente facilitando e incentivando o uso. O que leva tanto a uma melhor qualidade final e desempenho do sistema quanto a uma maior satisfação e geração de valor para o usuário. Consequentemente, aumentando assim o sucesso geral e financeiro do produto.

## Importância da Experiência do Usuário (UX)
A importância da experiência do usuário se dá tanto pelos benefícios que ela traz ao usuário quanto pelo papel dela de auxiliar o usuário a atingir seus objetivos no sistema. Assim, aumentando a satisfação do usuário e, consequentemente, o uso do produto.

A UX tem assim o poder de reduzir a frustração e aumentar a retenção do usuário. Pois seu papel como facilitadora e simplificadora do uso permite uma jornada mais confortável e eficiente ao usuário. Isso se dá pela função da UX de entender e se adequar ao usuário, além de prover soluções mais adequadas às suas particularidades.

Dessa forma, a importância da UX impacta diretamente tanto o usuário quanto os resultados do negócio, se mostrando assim essencial tanto por um quanto pelo outro motivo.

## O que é Arquitetura de Software?
A arquitetura de software é a disciplina responsável por estruturar e planejar o desenvolvimento de software, focando em desempenho, escalabilidade, resiliência e uso de boas práticas.
Assim, o papel dela é ser o pilar que dá estabilidade e sustenta todo o sistema do ponto de vista do planejamento estrutural.

Isso ocorre pois o foco da arquitetura de software está em planejar e criar a estrutura de um sistema que seja seguro, escalável, resiliente, eficiente, eficaz e legível. Ao mesmo tempo em que o seu foco em boas práticas permite a construção de um sistema facilmente manutenível e escalável.

Dessa forma, ao utilizar práticas de arquitetura de software, conseguimos melhorar diretamente a qualidade final do software, seja em aspectos técnicos, como requisitos funcionais e não funcionais, seja no alinhamento com a real necessidade do cliente. Assim, aumentando a qualidade e agregando mais valor ao software, e consequentemente, trazendo melhores resultados financeiros. 

## Como Utilizar a Aplicação
Para utilizar a aplicação, basta que o código-fonte do projeto seja baixado e executado como se apresenta no repositório. Assim, o usuário pode ter acesso à aplicação para rodá-la localmente e aproveitar suas funcionalidades para seu próprio projeto.

A PAEP foi construída para diminuir a distância entre os pais/responsáveis e a escola e facilitar o acompanhamento da vida escolar de seus filhos. Dessa forma, os principais beneficiários da aplicação são os alunos e suas famílias e a equipe de funcionários da gestão de uma escola.

Um exemplo de uso seria o painel servir como sistema de suporte da escola para aproximar o contato da escola com os pais e responsáveis dos alunos.

## Integração Contínua
A Integração Contínua é um processo na construção de sistemas que estrutura o ciclo de desenvolvimento em um fluxo automatizado de integração. É uma prática de equipe integrada, onde os desenvolvedores enviam commits para o repositório central múltiplas vezes. A cada envio de commits, o servidor é acionado para realizar a montagem da build num ambiente seguro e executar testes. Esse processo fornece um feedback instantâneo à equipe; isso garante que os bugs sejam identificados e corrigidos rapidamente.

### Integração Contínua no nosso projeto
Este projeto utiliza Integração Contínua (CI) por meio do GitHub Actions. Foi configurado um workflow para executar automaticamente o build do projeto. Assim, o programa é executado em uma máquina Linux com Python 3.12. Nesse processo, as dependências são instaladas e o sistema é executado para verificar se existem erros ou se a build é completada com sucesso. Dessa forma, validando a portabilidade e checando a integridade do sistema.

### Por que a CI é importante?
A integração contínua, para o iniciante que está aprendendo a programar, ajuda na construção de sua confiança, pois cria um ambiente seguro para a experimentação, possibilitando a execução de testes automatizados e assegurando que bugs sejam detectados rapidamente, dando confiança ao desenvolvedor nos seus projetos. Isso também ajuda na otimização do tempo, pois na integração contínua as respostas são ágeis, permitindo que o tempo gasto procurando problemas de integração seja redirecionado para o desenvolvimento produtivo.

A prática também melhora a colaboração e a comunicação em grupo, visto que os integrantes do grupo aprendem a dividir e coordenar melhor as tarefas. Toda essa automação estimula o iniciante a adotar boas práticas desde o início, criando sistemas com maior coesão e mais fáceis de manter. Ter essa introdução à integração contínua desde cedo atenua a distância entre a teoria e as metodologias ágeis, preparando o indivíduo para um excelente padrão de colaboração, qualidade e entregas frequentes que o futuro mercado de trabalho vai exigir.

