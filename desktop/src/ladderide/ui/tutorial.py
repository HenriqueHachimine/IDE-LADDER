"""Ajuda > Tutorial passo a passo: licoes guiadas que conferem o que o usuario fez.

Cada passo tem um texto, uma verificacao opcional (funcao que olha a janela principal: projeto,
compilacao, simulacao, ambiente, dispositivo) e, quando existe, um botao que executa a acao da IDE
correspondente. A janela nao e modal: o usuario segue os passos na IDE e o passo fica verde
sozinho quando a verificacao passa. O progresso fica salvo entre as sessoes.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from PySide6.QtCore import QSettings, Qt, QTimer
from PySide6.QtWidgets import (QComboBox, QDialog, QHBoxLayout, QLabel, QProgressBar, QPushButton, QTextBrowser,
                               QVBoxLayout)

from ..model.project import Coil, Contact, Parallel, Rung, TimerBox


@dataclass
class Step:
    title: str
    text: str
    check: Callable[["object"], bool] | None = None     # recebe a janela principal
    action: tuple[str, str] | None = None               # (rotulo do botao, chave em MainWindow.actions_)


@dataclass
class Lesson:
    title: str
    goal: str
    steps: list[Step] = field(default_factory=list)


# ------------------------------------------------------------ leitura do projeto
def _address(win, operand: str) -> str:
    """Endereco de um operando, resolvendo simbolos (Partida -> I0.0)."""
    op = (operand or "").strip()
    for s in win.project.symbols:
        if s.name.lower() == op.lower():
            return s.address.upper()
    return op.upper()


def _contacts(nodes) -> list[Contact]:
    out = []
    for n in nodes:
        if isinstance(n, Contact):
            out.append(n)
        elif isinstance(n, Parallel):
            for b in n.branches:
                out += _contacts(b)
    return out


def _parallels(nodes) -> list[Parallel]:
    out = []
    for n in nodes:
        if isinstance(n, Parallel):
            out.append(n)
            for b in n.branches:
                out += _parallels(b)
    return out


def _has(win, rung: Rung, kind: str, address: str) -> bool:
    return any(c.kind == kind and _address(win, c.operand) == address for c in _contacts(rung.condition))


def _coil(win, rung: Rung, address: str) -> bool:
    return any(isinstance(o, Coil) and o.kind == "OTE" and _address(win, o.operand) == address for o in rung.outputs)


def _rungs(win, pred) -> bool:
    return any(pred(r) for r in win.project.rungs)


def _motor_rung(win, r: Rung) -> bool:
    return _has(win, r, "XIC", "I0.0") and _has(win, r, "XIO", "I0.1") and _coil(win, r, "Q0.0")


def _sealed(win, r: Rung) -> bool:
    if not _motor_rung(win, r):
        return False
    for p in _parallels(r.condition):
        branches = [_contacts(b) for b in p.branches]
        start = any(any(c.kind == "XIC" and _address(win, c.operand) == "I0.0" for c in b) for b in branches)
        seal = any(any(c.kind == "XIC" and _address(win, c.operand) == "Q0.0" for c in b) for b in branches)
        if start and seal:
            return True
    return False


def _timer_rung(win, r: Rung) -> bool:
    return _has(win, r, "XIC", "Q0.0") and any(
        isinstance(o, TimerBox) and o.kind == "TON" and o.preset == 3000 for o in r.outputs)


def _fan_rung(win, r: Rung) -> bool:
    return any(c.kind == "XIC" and _address(win, c.operand).endswith(".DN") for c in _contacts(r.condition)) \
        and _coil(win, r, "Q0.1")


def _compiled(win) -> bool:
    return win.result is not None and win.result.ok


def _sim(win):
    sim = win.sim
    return sim if sim is not None and sim.active else None


def _output(win, k: int) -> bool:
    sim = _sim(win)
    return sim is not None and bool(sim.vm.outputs >> k & 1)


def _input(win, k: int) -> bool:
    sim = _sim(win)
    return sim is not None and sim.input(k)


def _symbol_for(win, address: str) -> bool:
    return any(s.address.upper() == address for s in win.project.symbols)


def _environment(win) -> bool:
    return win.env_panel.env is not None


def _environment_running(win) -> bool:
    return _environment(win) and _sim(win) is not None and win.project.environment == win.env_panel.env.id


def _device(win) -> bool:
    return win.device_panel.connected is True


# ------------------------------------------------------------------ licoes
LESSONS: list[Lesson] = [
    Lesson("1. Primeiro programa: partida e parada de motor",
           "Montar o circuito de selo (auto-retenção), compilar e testar na simulação.", [
               Step("Projeto novo",
                    "Abra <b>Arquivo → Novo</b> (Ctrl+N), dê um nome ao projeto e escolha o processador "
                    "<b>ESP32 Relay X8</b> (8 entradas e 8 relés). Ele define quais endereços existem.<br><br>"
                    "Se já estiver com um projeto vazio aberto, pode seguir para o próximo passo.",
                    action=("Novo projeto", "new")),
               Step("Contato da partida",
                    "Na paleta <b>Instruções</b> (à esquerda, grupo Contatos), arraste o <b>NA</b> para a rede 0. "
                    "Dê duplo clique no nome acima dele e digite <code>I0.0</code>: é o botão de partida.",
                    lambda w: _rungs(w, lambda r: _has(w, r, "XIC", "I0.0"))),
               Step("Contato da parada",
                    "Arraste um <b>contato NF</b> para depois do primeiro, na mesma rede, com o endereço "
                    "<code>I0.1</code>. Contatos em série fazem um E lógico: a rede só conduz com a partida "
                    "apertada <i>e</i> a parada solta.<br><br><small>Aqui o botão de parada é NA. Com um botão "
                    "NF de verdade (lê 1 quando solto) use um contato NA, como no exemplo de demonstração.</small>",
                    lambda w: _rungs(w, lambda r: _has(w, r, "XIC", "I0.0") and _has(w, r, "XIO", "I0.1"))),
               Step("Bobina do motor",
                    "Arraste uma <b>bobina</b> para a coluna de saídas da mesma rede, com o endereço "
                    "<code>Q0.0</code> (o relé 1 da placa).",
                    lambda w: _rungs(w, lambda r: _motor_rung(w, r))),
               Step("Selo (auto-retenção)",
                    "Sem o selo, o motor desliga ao soltar a partida. Clique com o botão direito no contato "
                    "<code>I0.0</code> → <b>Envolver em ramo paralelo</b> e, no ramo de baixo, coloque um "
                    "<b>contato NA</b> <code>Q0.0</code>. Ramos paralelos fazem um OU: a saída mantém a "
                    "própria rede ligada.",
                    lambda w: _rungs(w, lambda r: _sealed(w, r))),
               Step("Compilar",
                    "Aperte <b>F7</b> (Compilar). Erros e avisos aparecem no painel <b>Mensagens</b> com o "
                    "número da rede; clique numa mensagem para ir ao elemento.",
                    _compiled, ("Compilar agora", "compile")),
               Step("Simular",
                    "Aperte <b>F5</b> para executar. No painel <b>Simulador</b> (à direita), clique na entrada "
                    "<code>I0.0</code> para ligá-la. O que conduz fica verde no diagrama e a saída "
                    "<code>Q0.0</code> acende.",
                    lambda w: _output(w, 0), ("Executar (F5)", "sim_run")),
               Step("Testar o selo",
                    "Agora clique de novo em <code>I0.0</code> para soltar a partida. O motor deve continuar "
                    "ligado, preso pelo contato <code>Q0.0</code> do ramo paralelo.",
                    lambda w: _output(w, 0) and not _input(w, 0)),
               Step("Testar a parada",
                    "Clique em <code>I0.1</code> (parada): o motor desliga e continua desligado mesmo depois de "
                    "soltar a parada. Para voltar à edição, aperte <b>Shift+F5</b>.<br><br>"
                    "Pronto: esse é o circuito de partida e parada usado em quase todo comando de motor.",
                    lambda w: _sim(w) is not None and not _output(w, 0) and _input(w, 1)),
           ]),
    Lesson("2. Temporizador: ventilador 3 s depois do motor",
           "Usar um TON e o bit .DN para atrasar uma saída.", [
               Step("Nova rede",
                    "Pare a simulação (Shift+F5) e crie uma rede nova com <b>Ctrl+R</b> (ou arraste um elemento "
                    "para baixo da última rede).",
                    lambda w: len(w.project.rungs) >= 2, ("Nova rede", "rung_add")),
               Step("Temporizador TON",
                    "Na rede nova, coloque um <b>contato NA</b> <code>Q0.0</code> e, na saída, um "
                    "<b>TON</b> (temporizador na energização). Dê duplo clique no TON e ajuste o "
                    "<b>preset</b> para <code>3000</code> ms. Ele conta enquanto o motor estiver ligado.",
                    lambda w: _rungs(w, lambda r: _timer_rung(w, r))),
               Step("Saída do ventilador",
                    "Crie mais uma rede com um <b>contato NA</b> <code>T0.DN</code> (o bit de concluído do "
                    "temporizador; use o número do seu TON) e uma <b>bobina</b> <code>Q0.1</code>.",
                    lambda w: _rungs(w, lambda r: _fan_rung(w, r))),
               Step("Testar",
                    "Compile (F7), execute (F5) e ligue o motor com <code>I0.0</code>. A caixa do TON mostra o "
                    "acumulado (ACC) subindo; com 3 s, <code>T0.DN</code> liga e <code>Q0.1</code> acende. "
                    "Use <b>Ctrl+.</b> para acelerar o tempo simulado: o resultado é o mesmo.",
                    lambda w: _output(w, 0) and _output(w, 1), ("Executar (F5)", "sim_run")),
           ]),
    Lesson("3. Símbolos: nomes no lugar dos endereços",
           "Dar nomes às entradas e saídas para o programa ficar legível.", [
               Step("Abrir a aba Símbolos",
                    "Pare a simulação. Embaixo do diagrama, abra a aba <b>Símbolos</b>.",
                    None),
               Step("Nomear as entradas e saídas",
                    "Crie os símbolos <code>Partida</code> = <code>I0.0</code>, <code>Parada</code> = "
                    "<code>I0.1</code> e <code>Motor</code> = <code>Q0.0</code>. O diagrama, o C++ e o "
                    "simulador passam a mostrar os nomes, e você pode digitar o nome no lugar do endereço.",
                    lambda w: all(_symbol_for(w, a) for a in ("I0.0", "I0.1", "Q0.0"))),
               Step("Comentar a rede",
                    "Clique com o botão direito no número da rede → <b>Comentário da rede...</b> e escreva o que ela faz. "
                    "Na correção dos exercícios, redes comentadas e símbolos contam como documentação.",
                    lambda w: any(r.comment.strip() for r in w.project.rungs)),
           ]),
    Lesson("4. Ambiente animado: comandar um processo",
           "Ligar o programa a um processo simulado com sensores e alarmes.", [
               Step("Abrir o ambiente",
                    "Aperte <b>Ctrl+E</b> (ou o botão <b>Processo</b> da barra). No painel <b>Processo</b>, "
                    "escolha <b>Ambiente animado</b> e, na lista, o <b>Silo de envase</b>. Cada ambiente "
                    "mostra as entradas e saídas que usa.",
                    _environment, ("Abrir ambiente (Ctrl+E)", "environment")),
               Step("Abrir o exemplo",
                    "Clique em <b>Abrir exemplo</b> no painel do ambiente: carrega uma solução pronta, com "
                    "símbolos e comentários. (Se quiser guardar o seu projeto, salve antes com Ctrl+S.)",
                    lambda w: bool(w.project.environment) and len(w.project.rungs) > 3),
               Step("Executar com o processo",
                    "Aperte <b>F5</b> e clique nos botões desenhados na própria cena (por exemplo, START). "
                    "As saídas Q acionam motores e válvulas, e os sensores do processo viram entradas I. "
                    "Se a lógica fizer algo perigoso ou errado, o ambiente mostra um <b>alarme</b>.",
                    _environment_running, ("Executar (F5)", "sim_run")),
               Step("Explorar",
                    "Na pasta <code>examples/ambientes</code> há um exemplo para cada um dos ambientes. "
                    "Experimente mudar o exemplo, compilar de novo e ver o efeito no processo. "
                    "<b>Criar símbolos</b> adiciona ao seu projeto os nomes das E/S do ambiente.",
                    None),
           ]),
    Lesson("5. Placa ESP32: transferir e executar",
           "Mandar o programa para a placa (virtual ou real) e acompanhar online.", [
               Step("Ligar a placa virtual",
                    "Aperte <b>Ctrl+Shift+E</b> (Placa). No painel, clique em <b>Ligar ESP32 virtual</b>: é o "
                    "mesmo firmware do CLP rodando no PC, com o mesmo protocolo da placa real.",
                    None, ("Abrir a placa (Ctrl+Shift+E)", "esp32_sim")),
               Step("Conectar",
                    "Na aba <b>Dispositivo</b> (à direita), escolha o meio <b>Dispositivo virtual</b> (ou a porta "
                    "COM da placa real) e clique em <b>Conectar</b>.",
                    _device),
               Step("Verificar e transferir",
                    "Aperte <b>F9</b> (Dispositivo → Verificar para ESP32): o relatório confere o programa no "
                    "código C do firmware e os limites da placa. Depois aperte <b>F8</b> para transferir e "
                    "<b>RUN</b> para executar. Clique nas entradas desenhadas (IN1…) e veja os relés.",
                    None, ("Transferir (F8)", "device_transfer")),
               Step("Placa real",
                    "Na primeira vez com uma placa de verdade, grave o firmware em <b>Dispositivo → Gravar "
                    "firmware na placa...</b>. Se ela não entrar em gravação, segure BOOT, aperte e solte RST "
                    "e solte BOOT. Mantenha sempre uma parada de emergência física, independente do CLP.<br><br>"
                    "Fim do tutorial. O <b>Guia do usuário</b> (Ctrl+F1) detalha cada tela, e a "
                    "<b>Referência das instruções</b> (F1) explica cada instrução.",
                    None),
           ]),
]


class TutorialDialog(QDialog):
    """Janela nao modal com as licoes; confere o passo atual a cada meio segundo."""

    def __init__(self, win, parent=None):
        super().__init__(parent or win)
        self.win = win
        self.setWindowTitle("Tutorial passo a passo")
        self.setWindowFlag(Qt.Tool, True)                    # fica sobre a IDE sem cobrir a barra de tarefas
        self.resize(430, 460)
        self.settings = QSettings("CLP-ESP32", "LadderIDE")
        self.lessons = LESSONS
        self.lesson = min(int(self.settings.value("tutorial/lesson", 0)), len(self.lessons) - 1)
        self.step = int(self.settings.value("tutorial/step", 0))
        self.completed: set[tuple[int, int]] = set()

        self.combo = QComboBox()
        self.combo.addItems([lesson.title for lesson in self.lessons])
        self.combo.currentIndexChanged.connect(self._choose_lesson)
        self.goal = QLabel()
        self.goal.setWordWrap(True)
        self.goal.setObjectName("muted")
        self.progress = QProgressBar()
        self.progress.setTextVisible(True)
        self.text = QTextBrowser()
        self.text.setOpenExternalLinks(False)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.action_btn = QPushButton()
        self.action_btn.clicked.connect(self._run_action)
        self.prev_btn = QPushButton("◀ Anterior")
        self.prev_btn.clicked.connect(lambda: self._go(-1))
        self.next_btn = QPushButton("Próximo ▶")
        self.next_btn.setDefault(True)
        self.next_btn.clicked.connect(lambda: self._go(1))

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<b>Lição</b>"))
        layout.addWidget(self.combo)
        layout.addWidget(self.goal)
        layout.addWidget(self.progress)
        layout.addWidget(self.text, 1)
        layout.addWidget(self.status)
        row = QHBoxLayout()
        row.addWidget(self.action_btn)
        row.addStretch(1)
        row.addWidget(self.prev_btn)
        row.addWidget(self.next_btn)
        layout.addLayout(row)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._check)
        self.combo.setCurrentIndex(self.lesson)
        self._show()

    # ----------------------------------------------------------- navegacao
    @property
    def current(self) -> Step:
        return self.lessons[self.lesson].steps[self.step]

    def _choose_lesson(self, index: int) -> None:
        if index != self.lesson:
            self.lesson, self.step = index, 0
            self._show()

    def _go(self, delta: int) -> None:
        steps = self.lessons[self.lesson].steps
        target = self.step + delta
        if target >= len(steps):                           # fim da licao: vai para a proxima
            if self.lesson + 1 < len(self.lessons):
                self.lesson, self.step = self.lesson + 1, 0
                self.combo.setCurrentIndex(self.lesson)
            else:
                self.close()
                return
        elif target < 0:
            if self.lesson == 0:
                return
            self.lesson -= 1
            self.step = len(self.lessons[self.lesson].steps) - 1
            self.combo.setCurrentIndex(self.lesson)
        else:
            self.step = target
        self._show()

    def _show(self) -> None:
        lesson = self.lessons[self.lesson]
        self.step = max(0, min(self.step, len(lesson.steps) - 1))
        step = self.current
        self.goal.setText(lesson.goal)
        self.progress.setRange(0, len(lesson.steps))
        self.progress.setValue(self.step + 1)
        self.progress.setFormat(f"Passo {self.step + 1} de {len(lesson.steps)}")
        self.text.setHtml(f"<h3>{step.title}</h3><p>{step.text}</p>")
        self.action_btn.setVisible(step.action is not None)
        if step.action is not None:
            self.action_btn.setText(step.action[0])
        self.prev_btn.setEnabled(self.lesson > 0 or self.step > 0)
        last = self.lesson == len(self.lessons) - 1 and self.step == len(lesson.steps) - 1
        self.next_btn.setText("Concluir" if last else "Próximo ▶")
        self.settings.setValue("tutorial/lesson", self.lesson)
        self.settings.setValue("tutorial/step", self.step)
        self._check()

    def _run_action(self) -> None:
        if self.current.action is not None:
            act = self.win.actions_.get(self.current.action[1])
            if act is not None and act.isEnabled():
                act.trigger()
            self._check()

    # ---------------------------------------------------------- verificacao
    def check_current(self) -> bool | None:
        """True/False para passos com verificacao; None para passos so de leitura."""
        step = self.current
        if step.check is None:
            return None
        try:
            return bool(step.check(self.win))
        except Exception:                                  # projeto em estado intermediario: ainda nao feito
            return False

    def _check(self) -> None:
        ok = self.check_current()
        key = (self.lesson, self.step)
        if ok:
            self.completed.add(key)
        if ok is None:
            self.status.setText("Leia o passo e clique em <b>Próximo</b> quando terminar.")
            self.status.setStyleSheet("")
        elif ok or key in self.completed:
            self.status.setText("✔ Feito! Clique em <b>Próximo</b>.")
            self.status.setStyleSheet("color: #1e8449; font-weight: bold;")
        else:
            self.status.setText("Aguardando você fazer este passo na IDE… (pode avançar mesmo assim)")
            self.status.setStyleSheet("color: #9a6700;")

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.timer.start(500)

    def hideEvent(self, event) -> None:
        self.timer.stop()
        super().hideEvent(event)
