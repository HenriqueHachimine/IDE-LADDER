# Exemplos para o ESP32

Programas independentes para a placa ESP32 Relay X8. Gravar um exemplo
**substitui o firmware do CLP** na placa. Para voltar ao CLP (e usar a IDE para
transferir programas), grave o ambiente `esp32dev` de novo.

Os exemplos usam as mesmas rotinas de E/S do firmware (`src/io_board.cpp`) e a
mesma configuração (`src/board_config.h`): pinos dos 74HC595/74HC165,
polaridade e mapeamento. Se a placa for diferente, altere só o `board_config.h`.

Comandos (na pasta `firmware/`):

```powershell
pio run -e exemplo_teste_placa -t upload --upload-port COM5   # grava o exemplo
pio device monitor -b 115200                                   # monitor serial
pio run -e esp32dev -t upload --upload-port COM5               # volta ao firmware do CLP
```

No Linux, a porta é `/dev/ttyUSB0` ou `/dev/ttyACM0`.

| Exemplo | Ambiente PlatformIO | O que faz |
|---|---|---|
| `teste_placa/` | `exemplo_teste_placa` | Teste da placa pelo monitor serial: `1`–`8` liga/desliga OUT1–OUT8, `a` desliga todos, `c` aciona um relé por vez (0,5 s cada), `m` espelha cada entrada INk no relé OUTk, `s` mostra o estado e `h` mostra a ajuda. Confirma cada comando e mostra cada entrada e relé que muda, com o tempo em ms. |
| `ladder_portao/` | `exemplo_ladder_portao` | O programa LADDER do portão de garagem (`examples/ambientes/portao/portao.ladproj`) convertido em C++ pela IDE (painel Código C++ ou `ladderide.cli cpp`), rodando direto no ESP32 a cada 10 ms. Entradas I0.0 Abrir, I0.1 Fechar, I0.2 Parar (NF), I0.3/I0.4 fins de curso, I0.5 fotocélula; saídas Q0.0 sobe, Q0.1 desce, Q0.2–Q0.4 lâmpadas. No monitor serial: lista de E/S com os comentários dos símbolos e cada mudança de entrada, temporizador e saída; `s` = estado completo, `h` = ajuda. |

| `exemplo_esp32/` | `exemplo_esp32` | O projeto LADDER `examples/hardware/exemplo_esp32.ladproj` convertido em C++: partida com selo (I0.0 liga, I0.1 desliga → Q0.0), pisca de 0,5 s com o motor ligado (Q0.1), retardo de 3 s (I0.2 → Q0.2), contador de 5 pulsos (I0.3 conta, I0.4 zera → Q0.3), luz de escada de 5 s (I0.5 → Q0.4) e portas lógicas com I0.6/I0.7 (Q0.5 espelho, Q0.6 E, Q0.7 OU). Todas as botoeiras são NA. Monitor serial igual ao do `ladder_portao`. |

## Rodar os exemplos no simulador da IDE (sem a placa)

Na IDE, aba **Placa ESP32** (Ctrl+Shift+E): escolha **Exemplo Arduino: teste_placa**
(ou `ladder_portao`) na lista e clique em **Ligar**. A IDE compila o exemplo
para o PC com `g++`, junto com o `src/io_board.cpp` do firmware e uma camada
que imita o Arduino (`firmware/test/host/arduino_sim/`): pinos digitais,
`millis`/`delay` e `Serial`. Os GPIOs dos registradores ficam ligados a um
74HC595 e a um 74HC165 simulados **no nível dos sinais** (borda do clock,
latch, `/OE`), com a polaridade e a permutação de `board_config.h`:

- o desenho da placa mostra os relés e os níveis que o próprio código gerou
  nos registradores; clique nos bornes IN1–IN8 para acionar as entradas;
- a aba **Monitor serial** mostra o que o sketch imprime, e o campo de texto
  embaixo envia comandos (por exemplo `1`, `c`, `m` no `teste_placa`);
- **Reiniciar placa** executa o `setup()` de novo.

Limites: só existe o que os exemplos usam (pinos digitais, tempo, `Serial`).
Wi-Fi, FreeRTOS, interrupções e outros periféricos do ESP32 não existem no
simulador, e `Serial2` (RS-485) não está conectada. A fiação simulada segue o
`board_config.h`: o simulador confere a sequência de sinais do código, não a
fiação real da placa.

## Gerar o C++ de outro projeto

Para gerar o C++ de outro projeto e usá-lo no lugar do portão:

```powershell
python -m ladderide.cli cpp meu_projeto.ladproj -o ..\firmware\examples\ladder_portao\portao.cpp
```

Situação: os três exemplos **compilam** para o ESP32 (`pio run`), sem avisos,
mas **ainda não foram gravados nem testados na placa**. O caminho oficial do
projeto continua sendo o firmware do CLP, que recebe o programa pela IDE
(transferência, RUN/STOP e monitor online). O exemplo em C++ não tem
transferência, monitor nem estado seguro em falha: ele serve para mostrar
como o diagrama vira código para o microcontrolador.
