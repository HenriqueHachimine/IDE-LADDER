# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/);
versionamento semântico. A versão 1.0.0 fica reservada para depois dos
ensaios na placa real.

## [Não lançado]

### Documentação
- Tutoriais ilustrados de instalação para alunos em `docs/tutorial_instalacao/`: Windows (a partir
  do instalador `.exe`) e Linux (a partir do pacote `LadderIDE-linux-x86_64.tar.gz`, com o terminal,
  o `install.sh`, a porta serial e os problemas comuns). O pacote Linux da 0.9.0 foi gerado e
  testado no Ubuntu 24.04 (Wayland e X11) e anexado à release.
- Linux: no X11 o Qt precisa de `libxkbcommon-x11-0`, `libxcb-icccm4`, `libxcb-keysyms1`,
  `libxcb-shape0` e `libxcb-xkb1`, além da `libxcb-cursor0`; README e manual listavam só esta.
  O manual também dizia que o `install.sh` associa os `.ladproj`, mas ele só cria o atalho.

### Corrigido
- Prensa: o alarme "o martelo desceu com a emergência acionada" disparava mesmo com as válvulas
  cortadas na mesma varredura (inclusive no exemplo de referência), por causa dos ~1,4% de curso que o
  martelo desliza até parar. Agora só conta enquanto o CLP ainda comanda a descida.
- Guia do usuário (IDE e `docs/user-guide.md`): Verificar para ESP32 fica no menu Dispositivo, não em
  Programa; a barra de ferramentas não tem mais zoom; painéis Variáveis e Processo; lista de ambientes
  atualizada (32); faixas de endereço dependem do processador.
- O relatório do Verificar para ESP32 mandava trocar o controlador em "Programa > Propriedades"; o item
  fica em Editar > Propriedades do projeto.
- A janela Sobre mostrava "formato LDRB 1.0"; agora mostra a versão real do formato gerado.
- Elevador: uma chamada feita no andar enquanto a porta fechava continuava pendente mesmo quando a
  porta reabria (R10 do exercício 5), porque só a primeira abertura atendia chamadas. Além disso, o alarme de
  chamada esperando passou de 60 s para 90 s, porque o pior caso legítimo do coletivo seletivo leva
  cerca de 73 s.
- Compressores: o dreno removia 25 %/s, e a purga de 1,5 s pedida no exercício 9 não esvaziava o
  coletor com os dois motores ligados. Agora remove 60 %/s.
- Balança: N0 é inteiro, então um erro a menos de 1 g do limite da tolerância pode ser lido para
  qualquer lado. Nessa faixa, aprovar ou reprovar o recipiente não gera mais alarme.
- Nível PI: o alarme "longe do setpoint por mais de 40 s" disparava sempre na partida com setpoint de
  1500 mm, até com o exemplo de referência, porque o tanque leva 43 s para encher com a válvula toda
  aberta. Agora esse tempo não conta enquanto o comando está saturado na direção certa.
- Estacionamento: depois de um motorista desistir, o carro seguinte entrava no laço antes de o
  primeiro sair, e a desistência não aparecia como borda de descida do laço. Agora o carro seguinte
  espera fora do laço, e o motorista tenta o ticket uma última vez antes de desistir.
- Ambiente do QTA (rede/gerador), auditado com o roteiro do exercício 12:
  - partida difícil contava as tentativas desde que o ambiente abriu: seguindo o roteiro em ordem, o
    passo 5 pegava na 1ª tentativa. Agora vale para cada partida (a 1ª falha, a 2ª pega);
  - ligar "KR soldado" com o KR aberto fechava o contator sozinho e acusava curto entre fontes; agora
    só solda um contator que já está fechado;
  - com AUTOMÁTICO desligado (R13: gerador parado) a falta de rede gerava o alarme "Hospital sem
    energia ... com o gerador disponível";
  - "Sem combustível" não acionava a boia I0.5 (que só ligava depois de mais de 1 h de motor): agora o
    tanque vazio aparece em I0.5, e o R6 pode ser testado;
  - arranque sem o solenoide de combustível (Q0.1) girava o motor sem pegar e sem nenhuma indicação; a
    cena agora mostra "Gira no arranque mas não pega" e a descrição explica que o KG não ajuda a partir.
- Balança: o ambiente reprovava todo recipiente sem o ingrediente B, e no exercício 25 (só o
  ingrediente A) qualquer solução correta acabava com o alarme "Mais da metade dos recipientes fora da
  tolerância". Enquanto o programa nunca abrir a válvula B, agora só o A é conferido.
- Balança: com a válvula grossa de 300 g/s, cerca de 140 g ainda caíam depois do corte, e a troca
  grossa→fina em N1 − 40 pedida nos exercícios 25 e 26 passava do alvo (400 g viravam 503 g). A grossa
  agora enche a 50 g/s, e N1 − 40 erra só cerca de 2 g. O exemplo da balança passa a trocar 40 g antes
  do alvo, em vez de 150 g.
- Forno: com o ventilador em falha, o forno resfria só por perdas (R13 do exercício 3), e o ambiente
  acusava "A temperatura não acompanha o setpoint". Agora, com o ventilador em falha e o forno acima do
  setpoint, esse erro não é cobrado.
- Segunda revisão de UI/UX:
  - abas dos painéis da direita escritas duas vezes, sobrepostas (o Qt 6.12 deixava visível uma
    barra de abas antiga ao agrupar painéis e a cada `restoreState`);
  - paleta de instruções cortada (sem a 3ª coluna) depois de simular ou de diminuir a janela;
    agora ela nunca fica mais estreita que as 3 colunas;
  - blocos TON/TOF/RTO/CTU/CTD e de matemática sem o fio entre a caixa e o trilho direito;
  - comandos e velocidade repetidos no painel Simulador: ficam só na barra de ferramentas, e o
    painel passa a mostrar o controlador simulado;
  - ícones de Varredura (▶1), Passo (seta na lista de instruções) e Reiniciar (↻) redesenhados;
    Verificar ESP32 com texto e ícone claro; zoom sai da barra (continua em Exibir, Ctrl+/- e
    Ctrl+roda);
  - entradas comandadas pelo processo com legenda da borda tracejada e nome inteiro (cortava
    nomes com mais de 14 letras, ex.: `Sensor_Presen…`);
  - Novo projeto: placa do projeto, simulação e Arduino em destaque, famílias de referência
    (Allen-Bradley, WEG, Omron) recolhidas; a dica apontava para "Programa > Propriedades", que fica em Editar;
  - ambientes que precisam de mais E/S do que o controlador tem ficam desabilitados na lista,
    com o motivo, e o ambiente em uso mostra um aviso.
- Trocar o controlador em Programa → Propriedades só reduzia as E/S: ao passar de um de 8 E/S
  para um de 16, o projeto (e o Simulador de E/S) ficava com 8. Agora as E/S do projeto são sempre
  as do controlador: campos travados em Propriedades (menos no Personalizado) e projetos salvos com
  outras quantidades ajustados ao abrir; o Simulador de E/S mostra as quantidades no título.
- Painel Factory IO: a partir do 9º sensor/atuador o endereço aparecia como `I0.8`, `Q0.9`; agora
  `I1.0`, `Q1.1`.
- Revisão visual (auditoria de UX/UI): textos da interface, ambientes e mensagens com acentuação;
  botões padrão do Qt em português; setas das caixas numéricas e das listas desenhadas pelo tema;
  velocidade "1x (tempo real)" inteira na barra; selos de estado com cores do tema (o selo
  EXECUTANDO ofuscava no tema escuro); verde de sucesso e texto desabilitado com mais contraste;
  entradas comandadas por ambiente/Factory IO legíveis e com dica de quem comanda; grade de
  entradas que se adapta à largura do painel; nomes longos no diagrama quebram em duas linhas
  quando cabem, e a dica mostra nome e endereço.
- C++ gerado: numa rede com várias saídas, quando uma saída alterava um bit lido pela condição
  (ex.: `XIC Q0.0` → `OTU Q0.0` e `OTE Q0.1`), a condição era recalculada depois da alteração e o
  resultado divergia do CLP. Agora a condição é guardada antes, como no interpretador.
- Renomear um símbolo na tabela de símbolos deixava o diagrama com o nome antigo. Agora os
  operandos acompanham o novo nome (inclusive `Nome.DN`, `Nome.ACC`).

### Adicionado
- Exemplos de solução dos exercícios que ainda não tinham nenhum, testados com o roteiro de cada um
  sem alarmes do ambiente: 21 (`seletor_pecas_exemplo21`: registradores de bits N13–N15 com MUL/MEQ),
  23 (`detector_gas_exemplo23`: votação 2 de 3, disparo travado, purga e mediana verdadeira em N3),
  27 (`estufa_exemplo27`: pedidos com histerese e arbitragem; 7 dias simulados sem alarme) e
  29 (`ponte_rolante_exemplo29`: referenciamento e posicionamento a ±8 mm pelas duas bordas do encoder).
- Exemplos de placa em `examples/hardware`: `exemplo_esp32` (partida com selo, pisca, retardo, contador,
  luz de escada e portas lógicas, com botoeiras NA) e `pisca_reles` (relés em sequência, 1 s cada, sem
  entrada). O `exemplo_esp32` também em C++ no ambiente PlatformIO `exemplo_esp32` do firmware.
- Ajuda → Tutorial passo a passo (também na janela Sobre): cinco lições guiadas (partida e parada com
  selo, temporizador, símbolos, ambiente animado e placa ESP32). Cada passo se confirma sozinho
  conferindo o diagrama, a compilação, a simulação, o ambiente ou o dispositivo; o progresso fica salvo.
- Seis ambientes de manuseio de materiais com programa exemplo: separação por altura (rastreamento pelo
  encoder com registrador de deslocamento), pick & place XY (coordenadas calculadas e eixos por setpoint),
  armazém automático (mapa de ocupação e pedidos do operador), separação por peso (fila FIFO de palavras),
  convergência de esteiras (arbitragem entre filas com batentes) e estação de montagem (duas sequências em
  paralelo). Esteiras com acúmulo, caixas e emissores comuns em `envs/transport.py`.
- Sete ambientes novos com programa exemplo: controle de nível PI (malha contínua com anti-windup), paletizador
  (contadores aninhados), forno com rampa e patamar (perfil e controle proporcional ao tempo), controle de
  demanda de energia (projeção e corte por prioridade), transferência rede/gerador (retentativas e
  intertravamento), eclusa de navegação (permissivos e equalização) e lava-rápido (receita como máscara de bits).
- Kit de desenho comum (cartões, metais, tubulação com fluxo, tanques, válvulas, displays, manômetros, gráficos
  de tendência) e redesenho dos onze ambientes anteriores.
- Onze ambientes de simulação, cada um com um estilo de lógica diferente e com programa exemplo: partida
  estrela-triângulo (intertravamento e tempo morto), prensa bimanual (segurança), furadeira automática
  (etapas), passagem de nível (memória de sentido), estacionamento (contagem com display em N0), separação
  de peças (registrador de deslocamento), detecção de gás (votação 2 de 3 e alarmes), dosagem por balança
  (setpoint com corte antecipado adaptativo), estufa (faixas com histerese e hora do dia), ponte rolante
  (posicionamento por encoder) e máquina de venda (máquina de estados com dinheiro e troco).
- **Variáveis de memória** (aba Variáveis): boolean, inteira e float, com endereço automático e valor inicial aplicado a cada
  partida. Bloco **MOV**, registradores `F`, constantes float e formato **LDRB 2.1**. Float igual no simulador, no firmware e
  no C++ gerado, conferido por testes. Exige regravar o firmware.
- **Auditoria completa do sistema**: bugs, causas e soluções em `docs/bugs-corrigidos.md`.
- **Módulos de expansão** (Programa → Módulos de expansão, e botão na aba CLP real): até 3 módulos
  no CLIC-02 (CLW-02/8ER-D, 8ET-D, 8ER-A, 8ER-24A) e até 3 unidades CP1W nos CP1E de 30/40 pontos e
  NA20 (8ED, 8ER, 16ER, 20EDR1, 32ER, 40EDR e versões a transistor). As E/S do projeto somam as dos
  módulos; o diálogo mostra os endereços na IDE e no CLP (X/Y, CIO m/n); o desenho mostra os módulos
  encaixados; a ligação com o CLP real lê e escreve também as E/S dos módulos.
- Todas as variantes do Omron CP1E do manual W480 (tipos E, E(S), N, N(S1) e NA, saída a relé,
  transistor NPN ou PNP): 48 CPUs, em dois grupos na lista do novo projeto.
- A IDE aceita até 32 saídas (antes 16), como já aceitava 32 entradas; a placa continua com 16.
- **Controladores WEG CLIC-02 e Omron CP1E** na lista do novo projeto: CLIC-02 (12HR-D, 12HT-D,
  20HR-D, 20HT-D, 20VR-D, 20VT-D, 20HR-12D, 10HR-A, 20HR-A) e CP1E (E10, E14S, E20, E20S, E30S,
  E40S, N14, N20, N30, N40, NA20), com as E/S e a memória dos manuais.
- **Processo → CLP real**: o CLP desenhado (bornes e display do CLIC-02, LEDs do CP1E) com as E/S
  ao vivo, porta serial, protocolo, Testar, RUN/STOP e **Transmitir e executar** (compila, conecta
  e roda o programa da IDE com as entradas e saídas do CLP). CLIC-02 por Modbus RTU (RS-485,
  programa ponte M01..M08 → Q01..Q08); CP1E por Host Link (RS-232C, modo MONITOR, CIO 0/1 e
  100/101). Ao desconectar, as saídas do CLP são desligadas; se a serial cair, as entradas voltam a
  0 e a IDE reconecta.
- **Gravar C++ na placa** (Dispositivo, e botão na aba Código C++): compila o C++ do diagrama com
  o PlatformIO e grava no ESP32, Arduino UNO ou Mega pela USB. No UNO/Mega, um `io_board` gerado
  usa os pinos da aba Placa; o monitor serial usa `PLC_PRINTF`/`PLC_TEXT`, com os textos na flash
  no AVR (o UNO compila com 541 de 2048 bytes de RAM no exemplo do Simulador de E/S).
- **Factory IO: configuração do driver** espelhando a página do Modbus TCP/IP Server: Auto
  connect, Write/Read Digital, Write Register (Input ou Holding Registers, FC04/FC03), Read
  Register, Scale (valor bruto e de engenharia na tabela), Offset/Count até 256 pontos digitais e
  64 registradores, conferência ao editar, botão Padrão e **Testar** (lê uma vez sem escrever).
- **Controladores com mais de 16 entradas na simulação** (1747-L30 com 18, L40 com 24, MicroLogix
  Analog com 20): a IDE aceita até 32 entradas; a placa e o protocolo continuam em 16.
- **Novo projeto com lista de processadores** agrupada por família, como no RSLogix 500:
  placa do projeto e simulação, Arduino UNO e Mega 2560, Allen-Bradley SLC 500 modular
  (1747-L511 a L553, 5/01 a 5/05), MicroLogix 1000 e SLC 500 fixo (L20, L30, L40). Cada um
  limita E/S, variáveis e a memória de programa (instruções e redes); o compilador acusa
  "memória de programa esgotada". Os controladores Arduino/ESP32 ajustam a aba Placa.
- **Ambiente Simulador de E/S e BCD** (como o I/O Simulator e o BCD Simulator do LogixPro): uma
  botoeira por entrada e uma lâmpada por saída do controlador do projeto, botoeiras com tipo
  trocável (pulsador NA/NF, chave NA/NF), thumbwheel BCD em N0 e display BCD de N1. Ambientes
  podem se adaptar ao controlador (`configure`) e trocar registradores N com o simulador.
- **Ajuda > Guia do usuário** (Ctrl+F1, também no Sobre): guia ilustrado com as telas da IDE
  (janela, novo projeto, edição, símbolos, C++, blocos IL, simulação com ambiente, Factory IO,
  placa ESP32 e Arduino Mega, dispositivo, verificação, comunicação, tema escuro), sumário,
  busca e clique na imagem para ver em tamanho real. Conteúdo em `ladderide/help/`, incluído no
  instalador.
- **Ajuda > Como funciona a comunicação** (Shift+F1, também no Sobre): mapa clicável e ao vivo
  do caminho do programa (editor, compilador, simulador, ambiente, Factory IO, cliente LDP,
  transporte, firmware, relés, Modbus RTU), quadro LDP desenhado com exemplo real, tabelas de
  comandos e erros do `protocol.json`, sequência da transferência, mapeamento Modbus TCP do
  Factory IO e log do tráfego LDP.
- Arduino Mega no simulador da placa redesenhado: proporção da placa real, conectores na ordem
  da serigrafia com corpo plástico, ATmega2560 a 45°, 16U2, ICSP, regulador, e pinos dos relés
  (D22…) e das entradas (D38–D53) destacados; os fios saem pela borda sem cruzar o conector.
- Painel **Processo**: Ambiente animado, Factory IO e Placa ESP32/Arduino num só painel, com
  seletor e selo do que está ativo (antes eram três abas, embora só um seja usado por vez).
- Simulador da placa: escolha entre ESP32 Relay (1 a 8 relés), Arduino UNO (1 a 8) e Arduino
  Mega 2560 (1 a 16), cada uma desenhada (placa, pinos, módulo de relés, fios e botões de
  entrada). O dispositivo virtual aceita `--inputs`, `--outputs` e `--hardware`; o painel avisa
  quando o projeto tem mais E/S que a placa e oferece ajustar o projeto. Arduino só na simulação.
- Factory IO: a coluna Simbolo do painel é editável (duplo clique). Cria, renomeia ou remove o
  símbolo do endereço, atualizando o diagrama; a porta do driver vai no comentário.
- Relatório reestruturado segundo a ABNT (NBR 14724, 6024, 6028, 6023): capa, folha de rosto,
  resumo/abstract, listas, sumário, seções numeradas, quadros com fonte e referências;
  conteúdo atualizado (blocos numéricos, ambientes, Factory IO, padrões de projeto, 338 testes).
  `docs/report/build_docx.js` gera `relatorio.docx` formatado a partir de `relatorio.md`.
- Documentação dos padrões de projeto usados (`docs/design-patterns.md`: Adapter, Strategy,
  Template Method, Composite, Interpreter, Observer, Memento, Command, Facade, Factory Method,
  Registry/Plugin, máquina de estados, camadas e HAL) e ADR 0007 (Factory IO por Modbus TCP).
- Factory IO: a tabela do painel lista todas as portas do driver (Inputs, Input Regs, Coils,
  Holding Regs) com o endereço no CLP, o símbolo e o valor ao vivo; os registradores analógicos
  vão e vêm dos registradores N (FC04/FC16). No diagrama LADDER, duplo clique no endereço de um
  elemento (ou "Alterar endereço..." no botão direito) abre a escolha rápida do endereço, com a
  porta do Factory IO de cada um.
- Ligação com o Factory IO (Simulação → Factory IO): o simulador vira cliente Modbus TCP do driver
  *Modbus TCP/IP Server* e troca sensores (Inputs ou Coils → I) e atuadores (Q → Coils) a cada
  20 ms. Velocidade travada em 1× enquanto conectado, reconexão automática, sensores em 0 sem
  conexão e atuadores desligados ao desconectar. Comando `ladderide.cli factoryio` para
  diagnóstico. Cliente Modbus TCP próprio, sem dependências (`docs/factory-io.md`). Exemplo
  `examples/factoryio/esteira_lote.ladproj` (esteira com lote de 5 caixas e alarme de
  atolamento). Ainda não testado com o Factory IO real.
- Velocidade da simulação ajustável: valor digitado de 0,01× a 1000× ou "max", predefinições até
  100×, barra deslizante no painel Simulador, seletor na barra de ferramentas e atalhos
  Ctrl+. / Ctrl+, / Ctrl+;. O painel mostra a velocidade real e avisa quando o PC não acompanha
  (o resultado não muda, só fica mais lento). A velocidade fica salva entre sessões.
- Instalador do Windows (`scripts/build_installer.py` → `LadderIDE-Setup-<versão>.exe`): instala
  por usuário sem administrador, atalhos, associação de `.ladproj`, desinstalador; inclui os
  exemplos Arduino pré-compilados e o firmware com o esptool.
- Dispositivo → Gravar firmware na placa: grava o firmware do CLP pela USB com o esptool, com os
  mesmos parâmetros do `pio run -t upload`. Ainda não testado com a placa real.
- Escolha do controlador ao criar o projeto (ESP32 Relay X8, Somente simulação com 16 E/S,
  Personalizado), que limita entradas, saídas, memórias, temporizadores, contadores e
  registradores; o compilador confere os limites. Controladores do usuário em
  `~/.ladderide/controladores.json` (`docs/controllers.md`).
- Blocos de comparação (EQU, NEQ, LES, GRT, LEQ, GEQ, LIM, MEQ) e de matemática (ADD, SUB, MUL,
  DIV, SQR, NEG, TOD, FRD), com registradores `N0`–`N63` (inteiros de 32 bits), constantes,
  `Tn.ACC/PRE`, `Cn.ACC/PRE`, `IW0`/`QW0` e os bits S0.4 (estouro), S0.5 (zero), S0.6 (negativo).
  Paleta, diálogo, desenho com valores ao vivo, monitor de variáveis, blocos de instrução,
  C++ gerado e as duas VMs (Python e firmware), conferidas por vetores e fuzzing diferencial.
  Exemplo em `examples/math/blocos_numericos.ladproj`.
- **Formato LDRB 2.0** (cabeçalho de 36 bytes, tabela de constantes, instrução `ARG`) e projeto
  `.ladproj` versão 2. O firmware precisa ser regravado, e o programa transferido de novo, porque
  imagens 1.x são rejeitadas.
- Ambientes de simulação como plugins (`ladderide.envs`): silo de envase,
  semáforo de cruzamento e portão de garagem, com alarmes de erros de lógica,
  projetos de exemplo em `examples/ambientes/` e descoberta de ambientes do
  usuário em `~/.ladderide/ambientes/`.
- Verificação para o ESP32 (F9 e `ladderide.cli verify`): validação pela VM C
  do firmware, equivalência simulador × firmware, limites da placa e tempo de
  varredura medido no dispositivo.
- Blocos de instrução (F12 e `ladderide.cli il`): lista de instruções por rede,
  sincronizada com o diagrama e animada na simulação.
- Exemplos do ESP32 narram no monitor serial o que acontece: o `teste_placa` confirma cada
  comando e mostra cada entrada e relé que muda; o sketch gerado do LADDER (`ladder_portao`
  e qualquer projeto exportado em C++) lista entradas/saídas com os comentários dos símbolos e
  mostra cada mudança de entrada, temporizador, contador e saída (`s` = estado, `h` = ajuda).
  O modo sketch recompila mesmo com o exemplo ainda aberto em outra janela da IDE.
- Placa ESP32 roda os exemplos Arduino no PC (modo sketch): `firmware/test/host/arduino_sim`
  imita pinos, tempo e Serial, com 74HC595/74HC165 simulados no nível dos sinais; o sketch
  usa o `io_board.cpp` do firmware, o monitor serial mostra a saída e envia comandos.
- Exemplos para o ESP32 em `firmware/examples/` (ambientes PlatformIO
  `exemplo_teste_placa` e `exemplo_ladder_portao`): teste da placa pelo monitor serial e o
  programa do portão convertido em C++ rodando direto na placa. Compilam com `pio run`;
  não testados na placa. O C++ gerado passou a incluir `Arduino.h` e a evitar nomes de
  macros do Arduino.
- Simulador da placa ESP32 (painel Placa ESP32, Ctrl+Shift+E): liga o dispositivo virtual
  (firmware C no PC), desenha relés, entradas, GPIOs e os níveis elétricos nos registradores
  conforme `board_config.h`, lista toda a configuração com os itens a verificar e mostra o
  tráfego LDP (monitor serial) e o estado do firmware; reinício da placa virtual.
- Novos ambientes: elevador de 4 andares, linha de garrafas (enchimento, inspeção, rejeitor e
  encaixotamento), central de ar comprimido (dois compressores, pressostatos, térmicos e dreno) e
  misturador de batelada (fluxômetros, termostato, agitação e descarga), com programas de exemplo
  e testes em malha fechada.
- Código C++ (Ctrl+F7, painel ao lado dos blocos de instrução e
  `ladderide.cli cpp`): o diagrama traduzido para C++ legível a cada edição,
  sem precisar compilar, com erros marcados nas redes. O teste
  `test_codegen_cpp.py` compila o código com g++ e compara com o simulador
  varredura a varredura.
- Visual renovado: tema próprio, ícones, redes em cartões.
- Tema escuro (Exibir → Tema: claro, escuro ou seguir o Windows; Ctrl+Shift+T),
  aplicado sem reiniciar e lembrado entre sessões.

### Alterado
- `examples/ambientes/` organizado com uma pasta por ambiente: `examples/ambientes/<ambiente>/` guarda o
  projeto `.ladproj` e o `.lil` do exemplo daquele ambiente.
- Outros projetos na pasta de um ambiente (ex.: `portao_exemplo4_<aluno>.ladproj`) aparecem numa lista
  no botão **Abrir exemplo**, depois do exemplo da IDE. Os testes exigem o `.lil` só dos exemplos da
  IDE e conferem que cada projeto em `examples/ambientes/<ambiente>/` usa aquele ambiente.
- `scripts/build_app.py` empacota só os arquivos de `examples/` versionados no git; projetos ainda
  fora do git (ex.: exemplos de alunos em correção) não vão para o instalador.
- Os onze ambientes anteriores ficaram mais completos: estrela-triângulo reversível, prensa com válvula de
  segurança monitorada, furadeira com quebra-cavaco e vida da broca, passagem de nível em linha dupla,
  estacionamento de dois pisos, separação com o tipo de cada caixa escolhido pelo operador, gás com
  detectores analógicos e votação degradável, balança com tara e receita, estufa com irrigação, ponte
  rolante com guincho e eletroímã e máquina de venda com preços e troco de duas moedas.
- Suporte a Linux: fontes com alternativas (DejaVu, Noto, Ubuntu...),
  `scripts/build_app.py` gera o executável no Windows e no Linux (com
  `.tar.gz`, ícone, atalho de menu e `install.sh`), documentação de instalação
  e de acesso à porta serial (`dialout`). O dispositivo virtual em C passou a
  compilar no Linux (`_POSIX_C_SOURCE`, `nanosleep`). A suíte de testes roda nos
  dois sistemas.
- Física realista nos ambientes (`envs/physics.py`): inércia da esteira,
  fotocélula física, válvula com atraso, vazão de Torricelli e produto em queda
  no silo; veículos com IDM, zona de dilema no amarelo e pedestres a 1,3 m/s
  no semáforo; inércia, gravidade, histerese dos fins de curso e alarme de
  reversão no portão. Exemplos ajustados a esses efeitos.
- Disposição da tela revisada com um agente de UX: a janela cabe em 1366×768
  (antes exigia 1402 px de altura); colunas laterais com altura total;
  Ambiente embaixo do diagrama (cena e Simulador visíveis juntos); três barras
  de ferramentas pelo fluxo de trabalho; paleta oculta na simulação; menu
  Dispositivo com Verificar, Transferir, RUN, STOP e Monitor online; selo de
  modo e estado do ESP32 na barra de status; layout salvo, com "Restaurar
  layout padrão".
- Travar layout (Exibir → Travar layout, Ctrl+Alt+L, cadeado na barra de
  status): painéis e barras fixos, inclusive tamanhos; estado salvo.

### Corrigido
- Travamento ao arrastar um elemento para outra rede (a edição era aplicada
  dentro do evento de soltar, durante o laço de arrastar do Windows).

## [0.9.0] — 2026-10-16

### Adicionado
- Etapa 4: modelo de projeto `.ladproj` versionado, compilador com
  diagnósticos por rede/elemento, importador LIL/LDRB, simulador com tempo
  virtual (contínuo, por varredura, passo a passo), interface PySide6 com
  paleta de arrastar e soltar, fluxo de energia, símbolos, desfazer/refazer.
- Etapas 5–7: `plc_core` portátil (estados, carga transacional, varredura,
  watchdog, LDP, Modbus RTU somente leitura); firmware Arduino/PlatformIO
  (74HC595/74HC165, LittleFS atômico, FreeRTOS); dispositivo virtual;
  transportes serial/TCP/processo; cliente com retransmissão idempotente;
  painel do dispositivo e monitor online com reconexão; CLI.
- Etapa 8: execução dos vetores no dispositivo (`TEST_SCAN`), roteiro de
  ensaios de hardware, programas de teste de relés e entradas.
- Etapa 9: manual do usuário, roteiro da demonstração, relatório (com campos
  a preencher pelo grupo), executável Windows (PyInstaller) com `--smoke-test`.

### Pendente
- Ensaios H0–H14 na placa; confirmação de mapeamentos e polaridades.
- Execução da CI no GitHub (repositório remoto).

## [0.1.0] — 2026-10-16

### Adicionado
- Etapas 1–3: análise, ADRs, especificação LADDER, formato LDRB/LIL, VMs
  Python e C, vetores compartilhados e testes diferenciais.
