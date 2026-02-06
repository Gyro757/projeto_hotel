import flet as ft


class Cliente:
    def __init__(self, nome, telefone, email):
        self.nome = str(nome).strip()
        self.telefone = str(telefone).strip()
        self.email = str(email).strip().lower()

    def __str__(self):
        return f"{self.nome} | Tel: {self.telefone} | Email: {self.email}"


class Quarto:
    def __init__(self, n_quarto, t_quarto, p_diaria, status="DISPONIVEL"):
        self.n_quarto = int(n_quarto)
        self.t_quarto = str(t_quarto).strip()
        self.p_diaria = float(p_diaria)
        self.status = str(status).strip().upper()

    def __str__(self):
        return f"Quarto {self.n_quarto} | Tipo: {self.t_quarto} | Diária: R${self.p_diaria:.2f} | Status: {self.status}"


class Reserva:
    def __init__(self, id_reserva, cliente_email, n_quarto, d_checkin, d_checkout, status="ATIVA"):
        self.id_reserva = int(id_reserva)
        self.cliente_email = str(cliente_email).strip().lower()
        self.n_quarto = int(n_quarto)
        self.d_checkin = str(d_checkin).strip()
        self.d_checkout = str(d_checkout).strip()
        self.status = str(status).strip().upper()

    def __str__(self):
        return (
            f"Reserva #{self.id_reserva} | Cliente: {self.cliente_email} | Quarto: {self.n_quarto} | "
            f"{self.d_checkin} -> {self.d_checkout} | Status: {self.status}"
        )


class GerenciadorReserva:
    def __init__(self):
        self.reservas = []
        self.clientes = []
        self.quartos = []
        self._proximo_id_reserva = 1

    def _achar_cliente_por_email(self, email):
        email = str(email).strip().lower()
        for c in self.clientes:
            if c.email == email:
                return c
        return None

    def _achar_quarto_por_numero(self, n_quarto):
        n = int(n_quarto)
        for q in self.quartos:
            if q.n_quarto == n:
                return q
        return None

    def _achar_reserva_por_id(self, id_reserva):
        rid = int(id_reserva)
        for r in self.reservas:
            if r.id_reserva == rid:
                return r
        return None

    def _datas_validas(self, checkin, checkout):
        checkin = str(checkin).strip()
        checkout = str(checkout).strip()
        if not checkin or not checkout:
            return False
        return checkout > checkin

    def _quarto_tem_reserva_ativa(self, n_quarto):
        n = int(n_quarto)
        for r in self.reservas:
            if r.n_quarto == n and r.status == "ATIVA":
                return True
        return False

    def adicionar_cliente(self, nome, telefone, email):
        if self._achar_cliente_por_email(email) is not None:
            return False, "Já existe um cliente cadastrado com esse email."
        novo = Cliente(nome=nome, telefone=telefone, email=email)
        self.clientes.append(novo)
        return True, f"Cliente cadastrado:\n{novo}"

    def remover_cliente_por_email(self, email):
        c = self._achar_cliente_por_email(email)
        if c is None:
            return False, "Cliente não encontrado."
        for r in self.reservas:
            if r.cliente_email == c.email and r.status == "ATIVA":
                return False, "Não é possível remover: cliente possui reserva ATIVA."
        self.clientes.remove(c)
        return True, f"Cliente removido:\n{c}"

    def adicionar_quarto(self, n_quarto, t_quarto, p_diaria, status="DISPONIVEL"):
        if self._achar_quarto_por_numero(n_quarto) is not None:
            return False, "Já existe um quarto com esse número."
        st = str(status).strip().upper()
        if st not in ("DISPONIVEL", "OCUPADO", "MANUTENCAO"):
            st = "DISPONIVEL"
        novo = Quarto(n_quarto=n_quarto, t_quarto=t_quarto, p_diaria=p_diaria, status=st)
        self.quartos.append(novo)
        return True, f"Quarto adicionado:\n{novo}"

    def remover_quarto_por_numero(self, n_quarto):
        q = self._achar_quarto_por_numero(n_quarto)
        if q is None:
            return False, "Quarto não encontrado."
        if self._quarto_tem_reserva_ativa(q.n_quarto):
            return False, "Não é possível remover: quarto possui reserva ATIVA."
        self.quartos.remove(q)
        return True, f"Quarto removido:\n{q}"

    def marcar_quarto_status(self, n_quarto, status):
        q = self._achar_quarto_por_numero(n_quarto)
        if q is None:
            return False, "Quarto não encontrado."
        st = str(status).strip().upper()
        if st not in ("DISPONIVEL", "OCUPADO", "MANUTENCAO"):
            return False, "Status inválido. Use: DISPONIVEL, OCUPADO, MANUTENCAO."
        if st == "DISPONIVEL" and self._quarto_tem_reserva_ativa(q.n_quarto):
            return False, "Não pode marcar como DISPONIVEL: existe reserva ATIVA para esse quarto."
        q.status = st
        return True, f"Status atualizado:\n{q}"

    def criar_reserva(self, cliente_email, n_quarto, d_checkin, d_checkout):
        c = self._achar_cliente_por_email(cliente_email)
        if c is None:
            return False, "Cliente não encontrado (cadastre antes)."
        q = self._achar_quarto_por_numero(n_quarto)
        if q is None:
            return False, "Quarto não encontrado (cadastre antes)."
        if q.status != "DISPONIVEL":
            return False, f"Quarto não está disponível (status atual: {q.status})."
        if not self._datas_validas(d_checkin, d_checkout):
            return False, "Datas inválidas. Use YYYY-MM-DD e garanta que checkout > checkin."
        if self._quarto_tem_reserva_ativa(q.n_quarto):
            return False, "Este quarto já possui uma reserva ATIVA."
        rid = self._proximo_id_reserva
        self._proximo_id_reserva += 1
        r = Reserva(rid, c.email, q.n_quarto, d_checkin, d_checkout, "ATIVA")
        self.reservas.append(r)
        q.status = "OCUPADO"
        return True, f"Reserva criada:\n{r}"

    def cancelar_reserva(self, id_reserva):
        r = self._achar_reserva_por_id(id_reserva)
        if r is None:
            return False, "Reserva não encontrada."
        if r.status != "ATIVA":
            return False, f"Não é possível cancelar: reserva já está {r.status}."
        r.status = "CANCELADA"
        q = self._achar_quarto_por_numero(r.n_quarto)
        if q is not None and not self._quarto_tem_reserva_ativa(q.n_quarto):
            q.status = "DISPONIVEL"
        return True, f"Reserva cancelada:\n{r}"

    def finalizar_reserva(self, id_reserva):
        r = self._achar_reserva_por_id(id_reserva)
        if r is None:
            return False, "Reserva não encontrada."
        if r.status != "ATIVA":
            return False, f"Não é possível finalizar: reserva já está {r.status}."
        r.status = "FINALIZADA"
        q = self._achar_quarto_por_numero(r.n_quarto)
        if q is not None and not self._quarto_tem_reserva_ativa(q.n_quarto):
            q.status = "DISPONIVEL"
        return True, f"Reserva finalizada:\n{r}"


def main(page: ft.Page):
    page.title = "Sistema Hotel (Flet)"
    try:
        page.theme_mode = ft.ThemeMode.DARK
    except Exception:
        pass
    page.scroll = ft.ScrollMode.AUTO

    g = GerenciadorReserva()

    def snack(msg: str):
        page.snack_bar = ft.SnackBar(ft.Text(msg), open=True)
        page.update()

    # Tables
    clientes_table = ft.DataTable(
        columns=[ft.DataColumn(ft.Text("Nome")), ft.DataColumn(ft.Text("Telefone")), ft.DataColumn(ft.Text("Email"))],
        rows=[],
        expand=True,
    )
    quartos_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Nº")),
            ft.DataColumn(ft.Text("Tipo")),
            ft.DataColumn(ft.Text("Diária")),
            ft.DataColumn(ft.Text("Status")),
        ],
        rows=[],
        expand=True,
    )
    reservas_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID")),
            ft.DataColumn(ft.Text("Cliente (email)")),
            ft.DataColumn(ft.Text("Quarto")),
            ft.DataColumn(ft.Text("Check-in")),
            ft.DataColumn(ft.Text("Check-out")),
            ft.DataColumn(ft.Text("Status")),
        ],
        rows=[],
        expand=True,
    )

    def refresh_all():
        clientes_table.rows = [
            ft.DataRow(cells=[ft.DataCell(ft.Text(c.nome)), ft.DataCell(ft.Text(c.telefone)), ft.DataCell(ft.Text(c.email))])
            for c in g.clientes
        ]
        quartos_table.rows = [
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(str(q.n_quarto))),
                    ft.DataCell(ft.Text(q.t_quarto)),
                    ft.DataCell(ft.Text(f"R${q.p_diaria:.2f}")),
                    ft.DataCell(ft.Text(q.status)),
                ]
            )
            for q in sorted(g.quartos, key=lambda x: x.n_quarto)
        ]
        reservas_table.rows = [
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(str(r.id_reserva))),
                    ft.DataCell(ft.Text(r.cliente_email)),
                    ft.DataCell(ft.Text(str(r.n_quarto))),
                    ft.DataCell(ft.Text(r.d_checkin)),
                    ft.DataCell(ft.Text(r.d_checkout)),
                    ft.DataCell(ft.Text(r.status)),
                ]
            )
            for r in sorted(g.reservas, key=lambda x: x.id_reserva)
        ]
        page.update()

    # Dropdown options compatibility
    def mk_opts(vals):
        if hasattr(ft, "dropdown") and hasattr(ft.dropdown, "Option"):
            return [ft.dropdown.Option(v) for v in vals]
        if hasattr(ft, "DropdownOption"):
            return [ft.DropdownOption(v) for v in vals]
        if hasattr(ft, "Option"):
            return [ft.Option(v) for v in vals]
        return []

    # -------- Views
    # Clientes
    tf_nome = ft.TextField(label="Nome", expand=True)
    tf_telefone = ft.TextField(label="Telefone", expand=True)
    tf_email = ft.TextField(label="Email", expand=True)
    tf_email_remover = ft.TextField(label="Email para remover", expand=True)

    def add_cliente(_):
        ok, msg = g.adicionar_cliente(tf_nome.value, tf_telefone.value, tf_email.value)
        snack(msg)
        if ok:
            tf_nome.value = ""
            tf_telefone.value = ""
            tf_email.value = ""
            refresh_all()

    def del_cliente(_):
        ok, msg = g.remover_cliente_por_email(tf_email_remover.value)
        snack(msg)
        if ok:
            tf_email_remover.value = ""
            refresh_all()

    view_clientes = ft.Column(
        [
            ft.Text("Clientes", size=20, weight=ft.FontWeight.BOLD),
            ft.Row([tf_nome, tf_telefone, tf_email, ft.ElevatedButton("Cadastrar", on_click=add_cliente)]),
            ft.Row([tf_email_remover, ft.OutlinedButton("Remover", on_click=del_cliente)]),
            ft.Divider(),
            clientes_table,
        ],
        expand=True,
        spacing=12,
    )

    # Quartos
    tf_n_quarto = ft.TextField(label="Nº do quarto", width=170)
    tf_t_quarto = ft.TextField(label="Tipo", expand=True)
    tf_p_diaria = ft.TextField(label="Diária (ex: 150)", width=220)
    dd_status_quarto = ft.Dropdown(
        label="Status",
        width=240,
        value="DISPONIVEL",
        options=mk_opts(["DISPONIVEL", "OCUPADO", "MANUTENCAO"]),
    )

    tf_quarto_remover = ft.TextField(label="Nº do quarto para remover", width=260)
    tf_quarto_status = ft.TextField(label="Nº do quarto", width=170)
    dd_status_set = ft.Dropdown(
        label="Novo status",
        width=240,
        value="DISPONIVEL",
        options=mk_opts(["DISPONIVEL", "OCUPADO", "MANUTENCAO"]),
    )

    def add_quarto(_):
        try:
            ok, msg = g.adicionar_quarto(tf_n_quarto.value, tf_t_quarto.value, tf_p_diaria.value, dd_status_quarto.value)
        except Exception:
            ok, msg = False, "Dados inválidos. Verifique número do quarto e diária."
        snack(msg)
        if ok:
            tf_n_quarto.value = ""
            tf_t_quarto.value = ""
            tf_p_diaria.value = ""
            dd_status_quarto.value = "DISPONIVEL"
            refresh_all()

    def del_quarto(_):
        try:
            ok, msg = g.remover_quarto_por_numero(tf_quarto_remover.value)
        except Exception:
            ok, msg = False, "Número do quarto inválido."
        snack(msg)
        if ok:
            tf_quarto_remover.value = ""
            refresh_all()

    def set_status(_):
        try:
            ok, msg = g.marcar_quarto_status(tf_quarto_status.value, dd_status_set.value)
        except Exception:
            ok, msg = False, "Número do quarto inválido."
        snack(msg)
        if ok:
            tf_quarto_status.value = ""
            refresh_all()

    view_quartos = ft.Column(
        [
            ft.Text("Quartos", size=20, weight=ft.FontWeight.BOLD),
            ft.Row([tf_n_quarto, tf_t_quarto, tf_p_diaria, dd_status_quarto, ft.ElevatedButton("Cadastrar", on_click=add_quarto)]),
            ft.Row(
                [
                    tf_quarto_remover,
                    ft.OutlinedButton("Remover", on_click=del_quarto),
                    ft.Container(width=24),
                    tf_quarto_status,
                    dd_status_set,
                    ft.OutlinedButton("Atualizar status", on_click=set_status),
                ]
            ),
            ft.Divider(),
            quartos_table,
        ],
        expand=True,
        spacing=12,
    )

    # Reservas
    tf_email_res = ft.TextField(label="Email do cliente", expand=True)
    tf_quarto_res = ft.TextField(label="Nº do quarto", width=190)
    tf_checkin = ft.TextField(label="Check-in (YYYY-MM-DD)", width=240)
    tf_checkout = ft.TextField(label="Check-out (YYYY-MM-DD)", width=240)
    tf_id_reserva = ft.TextField(label="ID da reserva", width=210)

    def criar_reserva(_):
        try:
            ok, msg = g.criar_reserva(tf_email_res.value, tf_quarto_res.value, tf_checkin.value, tf_checkout.value)
        except Exception:
            ok, msg = False, "Dados inválidos. Verifique email, nº do quarto e datas."
        snack(msg)
        if ok:
            tf_email_res.value = ""
            tf_quarto_res.value = ""
            tf_checkin.value = ""
            tf_checkout.value = ""
            refresh_all()

    def cancelar_reserva(_):
        try:
            ok, msg = g.cancelar_reserva(tf_id_reserva.value)
        except Exception:
            ok, msg = False, "ID inválido."
        snack(msg)
        if ok:
            tf_id_reserva.value = ""
            refresh_all()

    def finalizar_reserva(_):
        try:
            ok, msg = g.finalizar_reserva(tf_id_reserva.value)
        except Exception:
            ok, msg = False, "ID inválido."
        snack(msg)
        if ok:
            tf_id_reserva.value = ""
            refresh_all()

    view_reservas = ft.Column(
        [
            ft.Text("Reservas", size=20, weight=ft.FontWeight.BOLD),
            ft.Row([tf_email_res, tf_quarto_res, tf_checkin, tf_checkout, ft.ElevatedButton("Criar reserva", on_click=criar_reserva)]),
            ft.Row([tf_id_reserva, ft.OutlinedButton("Cancelar", on_click=cancelar_reserva), ft.OutlinedButton("Finalizar", on_click=finalizar_reserva)]),
            ft.Divider(),
            reservas_table,
        ],
        expand=True,
        spacing=12,
    )

    # -------- Navegação sem Tabs
    content_area = ft.Container(padding=16, expand=True)
    current = {"key": "clientes"}

    def set_view(key: str):
        current["key"] = key
        if key == "clientes":
            content_area.content = view_clientes
        elif key == "quartos":
            content_area.content = view_quartos
        else:
            content_area.content = view_reservas
        page.update()

    top_bar = ft.Container(
        padding=16,
        content=ft.Row(
            [
                ft.Text("Sistema Hotel", size=22, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.OutlinedButton("Clientes", on_click=lambda e: set_view("clientes")),
                ft.OutlinedButton("Quartos", on_click=lambda e: set_view("quartos")),
                ft.OutlinedButton("Reservas", on_click=lambda e: set_view("reservas")),
                ft.Container(width=16),
                ft.OutlinedButton("Atualizar", on_click=lambda e: refresh_all()),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
    )

    page.add(top_bar, content_area)
    set_view("clientes")
    refresh_all()


ft.app(target=main)
