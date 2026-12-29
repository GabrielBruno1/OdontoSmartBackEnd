from app.core.config import Settings
from urllib.parse import urlencode


import logging
import re
import requests
from html import escape
from html.parser import HTMLParser
from markdown_it import MarkdownIt


logger = logging.getLogger(__name__)

class _EmailReportHTMLParser(HTMLParser):
    _ALLOWED_TAGS = {
        "a", "b", "blockquote", "br", "code", "div", "em", "h1", "h2",
        "h3", "h4", "h5", "h6", "hr", "i", "img", "li", "main", "ol",
        "p", "pre", "span", "strong", "table", "tbody", "td", "th",
        "thead", "tr", "ul",
    }
    _VOID_TAGS = {"br", "hr", "img"}
    _BLOCKED_CONTENT_TAGS = {"script", "style", "title"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.output: list[str] = []
        self._blocked_tag: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._blocked_tag:
            return
        if tag in self._BLOCKED_CONTENT_TAGS:
            self._blocked_tag = tag
            return
        if tag not in self._ALLOWED_TAGS:
            return

        safe_attrs: list[str] = []
        for name, value in attrs:
            if value is None:
                continue
            if name in {"class", "id", "title", "alt"}:
                safe_attrs.append(f'{name}="{escape(value, quote=True)}"')
            elif name == "href" and tag == "a":
                if value.strip().lower().startswith(("https://", "mailto:")):
                    safe_attrs.append(f'href="{escape(value, quote=True)}"')
            elif name == "src" and tag == "img":
                if value.strip().lower().startswith("https://"):
                    safe_attrs.append(f'src="{escape(value, quote=True)}"')
            elif name in {"colspan", "rowspan", "width", "height"}:
                if value.isdigit():
                    safe_attrs.append(f'{name}="{value}"')

        attrs_html = f" {' '.join(safe_attrs)}" if safe_attrs else ""
        self.output.append(f"<{tag}{attrs_html}>")

    def handle_endtag(self, tag: str) -> None:
        if self._blocked_tag:
            if tag == self._blocked_tag:
                self._blocked_tag = None
            return
        if tag in self._ALLOWED_TAGS and tag not in self._VOID_TAGS:
            self.output.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        if not self._blocked_tag:
            self.output.append(escape(data))


def _render_report_html(report: str) -> str:
    report = report.strip()
    report = re.sub(r"^```(?:html)?\s*|\s*```$", "", report, flags=re.IGNORECASE)

    document_start = re.search(
        r"(?i)<!doctype\s+html|<html\b|<body\b|<main\b", report
    )
    if document_start:
        report = report[document_start.start():]

    is_html = bool(document_start) or bool(re.search(
        r"<\s*/?\s*(?:a|b|blockquote|br|code|div|em|h[1-6]|hr|i|img|li|"
        r"main|ol|p|pre|span|table|tbody|td|th|thead|tr|ul)(?:\s|/?>)",
        report,
        flags=re.IGNORECASE,
    ))
    if not is_html:
        heading_number = 0
        markdown_lines = []
        for line in report.splitlines():
            heading = re.fullmatch(r"\s*\*\*(.+?)\*\*\s*", line)
            if heading:
                heading_number += 1
                level = 1 if heading_number == 1 else 2
                line = f'{"#" * level} {heading.group(1).strip()}'
            markdown_lines.append(line)
        report = MarkdownIt(
            "commonmark", {"html": False, "breaks": True}
        ).render("\n".join(markdown_lines))

    parser = _EmailReportHTMLParser()
    parser.feed(report)
    parser.close()
    rendered = "".join(parser.output).strip()
    return re.sub(r"(<br>)\s+", r"\1", rendered)




def _template_boas_vindas(app_url, nome_cliente: str) -> str:


        nome = escape(nome_cliente.strip() or "Cliente")
        url = escape(app_url, quote=True)


        return f"""
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport"
                  content="width=device-width, initial-scale=1.0">
            <meta name="color-scheme" content="light">
            <meta name="supported-color-schemes" content="light">


            <title>Bem-vindo à Ombraven</title>
        </head>


        <body style="
            margin: 0;
            padding: 0;
            background-color: #F3F5F9;
            font-family: Arial, Helvetica, sans-serif;
            color: #263247;
        ">


        <table width="100%" cellpadding="0" cellspacing="0"
               border="0" style="background-color: #F3F5F9;">


            <tr>
                <td align="center" style="padding: 40px 15px;">


                    <table width="600" cellpadding="0"
                           cellspacing="0" border="0"
                           style="
                               max-width: 600px;
                               width: 100%;
                               background: #FFFFFF;
                               border-radius: 12px;
                               overflow: hidden;
                           ">


                        <!-- HEADER -->
                        <tr>
                            <td align="center"
                                style="
                                    background: #101827;
                                    padding: 35px 20px;
                                ">


                                <h1 style="
                                    margin: 0;
                                    color: #FFFFFF;
                                    font-size: 28px;
                                    letter-spacing: 3px;
                                ">
                                    OMBRAVEN
                                </h1>


                                <p style="
                                    margin: 10px 0 0;
                                    color: #A8B5C7;
                                    font-size: 11px;
                                    letter-spacing: 2px;
                                ">
                                    TECNOLOGIA · GESTÃO · INOVAÇÃO
                                </p>


                            </td>
                        </tr>


                        <!-- CONTEÚDO -->
                        <tr>
                            <td style="padding: 40px 35px;">


                                <div style="
                                    display: inline-block;
                                    background: #E8F7EF;
                                    color: #16865B;
                                    padding: 8px 12px;
                                    border-radius: 5px;
                                    font-size: 11px;
                                    font-weight: bold;
                                ">
                                    ✓ CONTA CRIADA COM SUCESSO
                                </div>


                                <h2 style="
                                    color: #172338;
                                    font-size: 27px;
                                    line-height: 1.3;
                                    margin: 25px 0 15px;
                                ">
                                    Seja muito bem-vindo
                                    à Ombraven!
                                </h2>


                                <p style="
                                    font-size: 15px;
                                    color: #475569;
                                    line-height: 1.8;
                                ">
                                    Olá, <strong>{nome}</strong>!
                                </p>


                                <p style="
                                    font-size: 15px;
                                    color: #475569;
                                    line-height: 1.8;
                                ">
                                    É um prazer ter você conosco.
                                    Sua conta foi criada com sucesso
                                    e agora você faz parte do ambiente
                                    Ombraven.
                                </p>


                                <p style="
                                    font-size: 15px;
                                    color: #475569;
                                    line-height: 1.8;
                                ">
                                    Desenvolvemos nossa plataforma
                                    para proporcionar uma experiência
                                    eficiente, organizada e confiável,
                                    com recursos pensados para facilitar
                                    sua jornada.
                                </p>


                                <!-- STATUS -->
                                <table width="100%" cellpadding="0"
                                       cellspacing="0" border="0"
                                       style="
                                           background: #F3F6FA;
                                           border-radius: 8px;
                                           margin: 25px 0;
                                       ">


                                    <tr>
                                        <td style="padding: 22px;">


                                            <h3 style="
                                                margin: 0 0 18px;
                                                font-size: 16px;
                                                color: #172338;
                                            ">
                                                Sua conta está pronta
                                            </h3>


                                            <p style="
                                                color: #475569;
                                                font-size: 14px;
                                                margin: 10px 0;
                                            ">
                                                ✓ Cadastro realizado
                                            </p>


                                            <p style="
                                                color: #475569;
                                                font-size: 14px;
                                                margin: 10px 0;
                                            ">
                                                ✓ Conta criada com sucesso
                                            </p>


                                            <p style="
                                                color: #475569;
                                                font-size: 14px;
                                                margin: 10px 0;
                                            ">
                                                ✓ Acesso à plataforma
                                            </p>


                                        </td>
                                    </tr>
                                </table>


                                <!-- CTA -->
                                <table width="100%" cellpadding="0"
                                       cellspacing="0" border="0">


                                    <tr>
                                        <td align="center"
                                            style="padding: 15px 0 25px;">


                                            <a href="{url}"
                                               style="
                                                   display: inline-block;
                                                   background: #172338;
                                                   color: #FFFFFF;
                                                   text-decoration: none;
                                                   padding: 16px 35px;
                                                   border-radius: 6px;
                                                   font-size: 14px;
                                                   font-weight: bold;
                                               ">
                                                ACESSAR MINHA CONTA
                                            </a>


                                        </td>
                                    </tr>
                                </table>


                                <p style="
                                    font-size: 14px;
                                    line-height: 1.8;
                                    color: #64748B;
                                ">
                                    Estamos à disposição para ajudar
                                    sempre que precisar.
                                </p>


                                <p style="
                                    font-size: 14px;
                                    color: #263247;
                                    line-height: 1.7;
                                ">
                                    Atenciosamente,<br>
                                    <strong>Equipe Ombraven</strong>
                                </p>


                            </td>
                        </tr>


                        <!-- FOOTER -->
                        <tr>
                            <td align="center"
                                style="
                                    background: #F8FAFC;
                                    padding: 25px 20px;
                                    border-top: 1px solid #E8EDF3;
                                ">


                                <p style="
                                    font-size: 12px;
                                    color: #64748B;
                                    margin: 5px;
                                ">
                                    <strong>OMBRAVEN</strong>
                                </p>


                                <p style="
                                    font-size: 11px;
                                    color: #94A3B8;
                                    line-height: 1.7;
                                ">
                                    Tecnologia para evoluir.<br>
                                    Este é um e-mail automático.
                                    Por favor, não responda diretamente.
                                </p>


                                <p style="
                                    font-size: 11px;
                                    color: #94A3B8;
                                    margin-top: 15px;
                                ">
                                    © 2026 Ombraven. Todos os direitos reservados.
                                </p>


                            </td>
                        </tr>


                    </table>


                </td>
            </tr>


        </table>


        </body>
        </html>
        """


class ResendEmailClient:
    def __init__(self):
        settings = Settings()
        self.api_key = settings.RESEND_API_KEY
        self.remetente = settings.RESEND_FROM_EMAIL
        self.api_url = "https://api.resend.com/emails"




        


    def enviar_email_boas_vindas(self,            
            email_destino: str,
            nome_cliente: str) -> bool:
         
            if not self.api_key or not self.remetente:
                logger.error(
                    "RESEND_API_KEY e RESEND_FROM_EMAIL precisam estar configurados."
                )
                return False

            nome = escape(nome_cliente.strip() or "Cliente")

            boas_vindas_html = _template_boas_vindas(app_url= self.api_url, nome_cliente=nome)


            try:
                response = requests.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "from": self.remetente,
                        "to": [email_destino],
                        "subject": "OndoSmart | Ombraven",
                        "html": boas_vindas_html,
                    },
                    timeout=(5, 20),
                )
                response.raise_for_status()

                logger.info("E-mail de inspeção enviado pela API do Resend.")
                return True

            except requests.RequestException:
                logger.exception("Erro ao enviar e-mail pela API do Resend.")
                return False







    def enviar_email(
            self,
            email_destino: str,
            nome_cliente: str,
            estabelecimento: str,
            relatorio_de_inspecao: str,
            descricao_alteracao: str = "Relatório da I.A"
        ) -> bool:

            if not self.api_key or not self.remetente:
                logger.error(
                    "RESEND_API_KEY e RESEND_FROM_EMAIL precisam estar configurados."
                )
                return False

            nome = escape(nome_cliente.strip() or "Cliente")
            estabelecimento_html = escape(estabelecimento)
            relatorio_html = _render_report_html(relatorio_de_inspecao)

            texto = (
                f"""
        Olá, {nome_cliente.strip() or "Cliente"}!

        Estamos encaminhando o relatório da inspeção feita no {estabelecimento}.

        RELATÓRIO DA INSPEÇÃO:
        ====================================================
        {relatorio_de_inspecao}

        ====================================================

        Atenciosamente,
        Equipe Ombraven

        © 2026 Ombraven. Todos os direitos reservados.
                """.strip()
            )

            html = f"""
            <!DOCTYPE html>
            <html lang="pt-BR">

            <head>
                <meta charset="UTF-8">

                <meta name="viewport"
                    content="width=device-width, initial-scale=1.0">

                <meta name="color-scheme" content="light">

                <title>Atualização de conta | Ombraven</title>
                <style>
                    .inspection-report {{ color:#34423b; font-size:14px; line-height:1.6; }}
                    .inspection-report h1 {{ margin:0 0 18px; color:#174c3c; font-size:20px; line-height:1.3; }}
                    .inspection-report h2 {{ margin:20px 0 8px; color:#174c3c; font-size:16px; line-height:1.35; }}
                    .inspection-report p {{ margin:0 0 14px; color:#34423b; font-size:14px; line-height:1.7; }}
                    .inspection-report ul, .inspection-report ol {{ margin:0 0 14px; padding-left:22px; }}
                    .inspection-report li {{ margin:0 0 6px; }}
                    .inspection-report .ai-document {{ max-width:760px; margin:0 auto; }}
                    .inspection-report .email-title {{ color:#174c3c; font-size:20px; }}
                    .inspection-report .ai-title {{ color:#24332d; font-size:15pt; }}
                    .inspection-report .ai-section {{ color:#174c3c; font-size:11pt; }}
                    .inspection-report .ai-paragraph {{ color:#34423b; font-size:10pt; line-height:1.55; }}
                    .inspection-report .ai-list {{ color:#34423b; font-size:10pt; line-height:1.55; }}
                </style>
            </head>

            <body style="
                margin:0;
                padding:0;
                background:#F3F5F9;
                font-family:Arial,Helvetica,sans-serif;
                color:#263247;
            ">

            <table width="100%" cellpadding="0"
                cellspacing="0" border="0"
                style="background:#F3F5F9;">

                <tr>
                    <td align="center" style="padding:40px 15px;">

                        <table width="600" cellpadding="0"
                            cellspacing="0" border="0"
                            style="
                                max-width:600px;
                                width:100%;
                                background:#FFFFFF;
                                border-radius:12px;
                                overflow:hidden;
                            ">

                            <!-- HEADER -->
                            <tr>
                                <td align="center"
                                    style="
                                        background:#101827;
                                        padding:35px 20px;
                                    ">

                                    <h1 style="
                                        margin:0;
                                        color:#FFFFFF;
                                        font-size:28px;
                                        letter-spacing:3px;
                                    ">
                                        OMBRAVEN
                                    </h1>

                                    <p style="
                                        margin:10px 0 0;
                                        color:#A8B5C7;
                                        font-size:11px;
                                        letter-spacing:2px;
                                    ">
                                        TECNOLOGIA · GESTÃO · INOVAÇÃO
                                    </p>

                                </td>
                            </tr>

                            <!-- CONTENT -->
                            <tr>
                                <td style="padding:40px 35px;">

                                    <!-- ÍCONE -->
                                    <div style="
                                        text-align:center;
                                        margin-bottom:25px;
                                    ">

                                        <div style="
                                            display:inline-block;
                                            background:#EAF2FF;
                                            border-radius:50%;
                                            padding:20px;
                                            font-size:30px;
                                        ">
                                            📋
                                        </div>

                                        <p style="
                                            color:#2563EB;
                                            font-size:11px;
                                            font-weight:bold;
                                            letter-spacing:1px;
                                        ">
                                            Relatório da Inspeção
                                        </p>

                                    </div>

                                    <h2 style="
                                        color:#172338;
                                        font-size:26px;
                                        line-height:1.4;
                                        text-align:center;
                                        margin:0 0 25px;
                                    ">
                                        Suas informações
                                        foram atualizadas!
                                    </h2>

                                    <p style="
                                        color:#475569;
                                        font-size:15px;
                                        line-height:1.8;
                                    ">
                                        Olá, <strong>{nome}</strong>!
                                    </p>

                                    <p style="
                                        color:#475569;
                                        font-size:15px;
                                        line-height:1.8;
                                    ">

        Estamos encaminhando o relatório da inspeção feita no {estabelecimento_html}.

                                    </p>

                        
                                    



                                    <!-- RELATÓRIO DA INSPEÇÃO -->
                                    <table width="100%" cellpadding="0"
                                        cellspacing="0" border="0"
                                        style="
                                            background:#F3F6FA;
                                            border-radius:8px;
                                            margin:25px 0;
                                        ">

                                        <tr>
                                            <td style="padding:22px;">

                                                <p style="
                                                    color:#172338;
                                                    font-size:14px;
                                                    font-weight:bold;
                                                    margin:0 0 15px;
                                                ">
                                                    📌 Relatório da Inspeção
                                                </p>

                                                <div class="inspection-report" style="
                                                    color:#475569;
                                                    font-size:14px;
                                                    line-height:1.8;
                                                    margin:0;
                                                ">
                                                    {relatorio_html}
                                                </div>

                                            </td>
                                        </tr>

                                    </table>

                                    <!-- INFORMAÇÃO -->

                                    

                                    <!-- ALERTA -->


                                    <p style="
                                        color:#263247;
                                        font-size:14px;
                                        line-height:1.7;
                                        margin-top:30px;
                                    ">
                                        Agradecemos por confiar em nossos
                                        serviços.
                                    </p>

                                    <p style="
                                        color:#263247;
                                        font-size:14px;
                                        line-height:1.7;
                                    ">
                                        Atenciosamente,<br>
                                        <strong>Equipe Ombraven</strong>
                                    </p>

                                </td>
                            </tr>

                            <!-- FOOTER -->
                            <tr>
                                <td align="center"
                                    style="
                                        background:#F8FAFC;
                                        padding:25px 20px;
                                        border-top:1px solid #E8EDF3;
                                    ">

                                    <p style="
                                        color:#64748B;
                                        font-size:12px;
                                    ">
                                        <strong>OMBRAVEN</strong>
                                    </p>

                                    <p style="
                                        color:#94A3B8;
                                        font-size:11px;
                                        line-height:1.8;
                                    ">
                                        Tecnologia para evoluir.<br>
                                        © 2026 Ombraven.
                                        Todos os direitos reservados.
                                    </p>

                                </td>
                            </tr>

                        </table>

                    </td>
                </tr>

            </table>

            </body>
            </html>
            """

            try:
                response = requests.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "from": self.remetente,
                        "to": [email_destino],
                        "subject": "Relatório da Inspeção | Ombraven",
                        "text": texto,
                        "html": html,
                    },
                    timeout=(5, 20),
                )
                response.raise_for_status()

                logger.info("E-mail de inspeção enviado pela API do Resend.")
                return True

            except requests.RequestException:
                logger.exception("Erro ao enviar e-mail pela API do Resend.")
                return False




    def enviar_email_confirmacao(
        self,
        email_destino: str,
        nome_cliente: str,
        token: str,
    ) -> bool:

        nome = escape(nome_cliente.strip() or "Cliente")

        # O token deve ser URL-safe e ter validade limitada.
        link_confirmacao = (
            f"{self.api_url}/auth/confirmar-email"
            f"?token={token}"
        )

        link_html = escape(link_confirmacao, quote=True)

      
        # Versão texto puro.
        texto = f"""
Olá, {nome_cliente}!

Estamos quase terminando a configuração da sua conta Ombraven.

Para confirmar seu endereço de e-mail e ativar sua conta,
acesse o link abaixo:

{link_confirmacao}

Por segurança, este link possui prazo de validade
e deve ser utilizado apenas uma vez.

Se você não realizou esse cadastro, ignore esta mensagem.

Atenciosamente,
Equipe Ombraven

© 2026 Ombraven. Todos os direitos reservados.
            """.strip()
        

        # Versão HTML.
        html = f"""
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport"
                  content="width=device-width, initial-scale=1.0">
            <meta name="color-scheme" content="light">
        </head>

        <body style="
            margin:0;
            padding:0;
            background:#F3F5F9;
            font-family:Arial,Helvetica,sans-serif;
            color:#263247;
        ">

        <table width="100%" cellpadding="0"
               cellspacing="0" border="0"
               style="background:#F3F5F9;">

            <tr>
                <td align="center" style="padding:40px 15px;">

                    <table width="600" cellpadding="0"
                           cellspacing="0" border="0"
                           style="
                               max-width:600px;
                               width:100%;
                               background:#FFFFFF;
                               border-radius:12px;
                               overflow:hidden;
                           ">

                        <!-- CABEÇALHO -->
                        <tr>
                            <td align="center"
                                style="
                                    background:#101827;
                                    padding:35px 20px;
                                ">

                                <h1 style="
                                    margin:0;
                                    color:#FFFFFF;
                                    font-size:28px;
                                    letter-spacing:3px;
                                ">
                                    OMBRAVEN
                                </h1>

                                <p style="
                                    margin:10px 0 0;
                                    color:#A8B5C7;
                                    font-size:11px;
                                    letter-spacing:2px;
                                ">
                                    TECNOLOGIA · GESTÃO · INOVAÇÃO
                                </p>

                            </td>
                        </tr>

                        <!-- CONTEÚDO -->
                        <tr>
                            <td style="padding:40px 35px;">

                                <div style="
                                    text-align:center;
                                    margin-bottom:25px;
                                ">

                                    <div style="
                                        display:inline-block;
                                        background:#EAF2FF;
                                        border-radius:50%;
                                        padding:20px;
                                        font-size:30px;
                                    ">
                                        ✉
                                    </div>

                                    <p style="
                                        color:#2563EB;
                                        font-size:11px;
                                        font-weight:bold;
                                        letter-spacing:1px;
                                    ">
                                        VERIFICAÇÃO DE CADASTRO
                                    </p>

                                </div>

                                <h2 style="
                                    color:#172338;
                                    font-size:26px;
                                    line-height:1.4;
                                    text-align:center;
                                    margin:0 0 20px;
                                ">
                                    Confirme seu endereço
                                    de e-mail
                                </h2>

                                <p style="
                                    color:#475569;
                                    font-size:15px;
                                    line-height:1.8;
                                ">
                                    Olá, <strong>{nome}</strong>!
                                </p>

                                <p style="
                                    color:#475569;
                                    font-size:15px;
                                    line-height:1.8;
                                ">
                                    Estamos quase terminando a
                                    configuração da sua conta Ombraven.
                                </p>

                                <p style="
                                    color:#475569;
                                    font-size:15px;
                                    line-height:1.8;
                                ">
                                    Para proteger sua conta e garantir
                                    a autenticidade do cadastro,
                                    precisamos confirmar que este
                                    endereço de e-mail pertence a você.
                                </p>

                                <!-- AVISO -->
                                <table width="100%" cellpadding="0"
                                       cellspacing="0" border="0"
                                       style="
                                           background:#F3F6FA;
                                           border-radius:8px;
                                           margin:25px 0;
                                       ">

                                    <tr>
                                        <td style="padding:20px;">

                                            <p style="
                                                color:#64748B;
                                                font-size:11px;
                                                font-weight:bold;
                                                margin:0 0 8px;
                                            ">
                                                SUA PRÓXIMA ETAPA
                                            </p>

                                            <p style="
                                                color:#172338;
                                                font-size:15px;
                                                line-height:1.6;
                                                margin:0;
                                            ">
                                                Clique no botão abaixo
                                                para confirmar seu
                                                endereço de e-mail.
                                            </p>

                                        </td>
                                    </tr>

                                </table>

                                <!-- BOTÃO -->
                                <table width="100%" cellpadding="0"
                                       cellspacing="0" border="0">

                                    <tr>
                                        <td align="center"
                                            style="padding:15px 0 25px;">

                                            <a href="{link_html}"
                                               target="_blank"
                                               style="
                                                   display:inline-block;
                                                   background:#172338;
                                                   color:#FFFFFF;
                                                   text-decoration:none;
                                                   padding:17px 35px;
                                                   border-radius:6px;
                                                   font-size:14px;
                                                   font-weight:bold;
                                               ">
                                                CONFIRMAR MEU E-MAIL
                                            </a>

                                        </td>
                                    </tr>

                                </table>

                                <p style="
                                    color:#64748B;
                                    font-size:13px;
                                    line-height:1.7;
                                ">
                                    Por segurança, este link é pessoal,
                                    de uso único e possui prazo de
                                    validade.
                                </p>

                                <p style="
                                    color:#64748B;
                                    font-size:13px;
                                    line-height:1.7;
                                ">
                                    Se você não realizou esse cadastro,
                                    nenhuma ação é necessária.
                                    Basta ignorar esta mensagem.
                                </p>

                                <p style="
                                    color:#263247;
                                    font-size:14px;
                                    line-height:1.7;
                                ">
                                    Atenciosamente,<br>
                                    <strong>Equipe Ombraven</strong>
                                </p>

                            </td>
                        </tr>

                        <!-- RODAPÉ -->
                        <tr>
                            <td align="center"
                                style="
                                    background:#F8FAFC;
                                    padding:25px 20px;
                                    border-top:1px solid #E8EDF3;
                                ">

                                <p style="
                                    color:#64748B;
                                    font-size:12px;
                                ">
                                    <strong>OMBRAVEN</strong>
                                </p>

                                <p style="
                                    color:#94A3B8;
                                    font-size:11px;
                                    line-height:1.8;
                                ">
                                    Tecnologia para evoluir.<br>
                                    © 2026 Ombraven.
                                    Todos os direitos reservados.
                                </p>

                            </td>
                        </tr>

                    </table>

                </td>
            </tr>

        </table>

        </body>
        </html>
        """
        try:
                response = requests.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "from": self.remetente,
                        "to": [email_destino],
                        "subject": "Email de Comfirmação | Ombraven",
                        "text": texto,
                        "html": html,
                    },
                    timeout=(5, 20),
                )
                response.raise_for_status()

                logger.info("E-mail de comfirmação de email enviado com sucesso.")
                return True

        except requests.RequestException:
                logger.exception("Erro ao enviar e-mail pela API do Resend.")
                return False





    def enviar_email_codigo_de_verificacao(
        self,
        email_destino: str,
        nome_cliente: str,
        codigo_de_verificacao: str
    ) -> bool:
        nome = escape(nome_cliente.strip() or "Cliente")
        codigo_de_verificacao_email = escape(str(codigo_de_verificacao).strip())

        texto = f"""
        Olá, {nome}!

        Estamos quase finalizando! Para concluir o cadastro da sua conta Ombraven, precisamos confirmar seu endereço de e-mail.

        Para confirmar seu e-mail, insira o código de verificação abaixo na tela de confirmação de e-mail do aplicativo:

        {codigo_de_verificacao_email}

        Este código é pessoal, temporário e pode ser utilizado apenas uma vez.

        Se você não realizou esse cadastro, ignore esta mensagem.

        Atenciosamente,
        Equipe Ombraven

        © 2026 Ombraven. Todos os direitos reservados.
        """.strip()


        html = f"""
        <!DOCTYPE html>
        <html lang="pt-BR">

        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <meta name="color-scheme" content="light">
            <meta name="supported-color-schemes" content="light">

            <title>Confirmação de e-mail | Ombraven</title>
        </head>

        <body style="
            margin:0;
            padding:0;
            background-color:#F1F4F8;
            font-family:Arial,Helvetica,sans-serif;
            color:#263247;
        ">

            <table width="100%" cellpadding="0" cellspacing="0" border="0"
                role="presentation"
                style="background-color:#F1F4F8;">

                <tr>
                    <td align="center" style="padding:40px 15px;">

                        <table width="100%" cellpadding="0" cellspacing="0"
                            border="0" role="presentation"
                            style="
                                max-width:560px;
                                background-color:#FFFFFF;
                                border-radius:12px;
                                overflow:hidden;
                            ">

                            <!-- HEADER -->
                            <tr>
                                <td align="center"
                                    style="
                                        background-color:#101827;
                                        padding:35px 20px;
                                    ">

                                    <h1 style="
                                        margin:0;
                                        color:#FFFFFF;
                                        font-size:27px;
                                        font-weight:700;
                                        letter-spacing:4px;
                                    ">
                                        OMBRAVEN
                                    </h1>

                                    <p style="
                                        margin:10px 0 0;
                                        color:#9CAFC5;
                                        font-size:10px;
                                        letter-spacing:2px;
                                    ">
                                        TECNOLOGIA · GESTÃO · INOVAÇÃO
                                    </p>

                                </td>
                            </tr>

                            <!-- CONTEÚDO -->
                            <tr>
                                <td style="padding:40px 35px 35px;">

                                    <p style="
                                        margin:0 0 12px;
                                        color:#2563EB;
                                        font-size:11px;
                                        font-weight:bold;
                                        letter-spacing:1.5px;
                                        text-align:center;
                                    ">
                                        SEGURANÇA DA CONTA
                                    </p>

                                    <h2 style="
                                        margin:0 0 25px;
                                        color:#172338;
                                        font-size:25px;
                                        line-height:1.4;
                                        text-align:center;
                                    ">
                                        Confirme seu e-mail
                                    </h2>

                                    <p style="
                                        margin:0 0 16px;
                                        color:#475569;
                                        font-size:15px;
                                        line-height:1.8;
                                    ">
                                        Olá, <strong>{nome}</strong>!
                                    </p>

                                    <p style="
                                        margin:0 0 18px;
                                        color:#475569;
                                        font-size:15px;
                                        line-height:1.8;
                                    ">
                                        Seja bem-vindo à Ombraven!

                                        Para concluir seu cadastro e garantir
                                        a segurança da sua conta, precisamos
                                        confirmar que este endereço de e-mail
                                        pertence a você.
                                    </p>

                                    <p style="
                                        margin:0 0 25px;
                                        color:#475569;
                                        font-size:15px;
                                        line-height:1.8;
                                        text-align:center;
                                    ">
                                        Digite o código de verificação abaixo
                                        na tela de confirmação de e-mail
                                        do aplicativo.
                                    </p>

                                    <!-- CÓDIGO DE VERIFICAÇÃO -->
                                    <table width="100%" cellpadding="0"
                                        cellspacing="0" border="0"
                                        role="presentation"
                                        style="
                                            background-color:#F4F7FB;
                                            border:1px solid #E2E8F0;
                                            border-radius:10px;
                                        ">

                                        <tr>
                                            <td align="center"
                                                style="padding:28px 15px;">

                                                <p style="
                                                    margin:0 0 15px;
                                                    color:#64748B;
                                                    font-size:11px;
                                                    font-weight:bold;
                                                    letter-spacing:1.5px;
                                                ">
                                                    CÓDIGO DE CONFIRMAÇÃO
                                                </p>

                                                <p style="
                                                    margin:0;
                                                    color:#172338;
                                                    font-family:Arial,Helvetica,sans-serif;
                                                    font-size:32px;
                                                    font-weight:bold;
                                                    letter-spacing:8px;
                                                    line-height:1.5;
                                                ">
                                                    {codigo_de_verificacao_email}
                                                </p>

                                                <p style="
                                                    margin:15px 0 0;
                                                    color:#94A3B8;
                                                    font-size:11px;
                                                ">
                                                    Utilize este código no aplicativo.
                                                </p>

                                            </td>
                                        </tr>

                                    </table>

                                    <!-- INSTRUÇÕES -->
                                    <table width="100%" cellpadding="0"
                                        cellspacing="0" border="0"
                                        role="presentation"
                                        style="margin-top:25px;">

                                        <tr>
                                            <td valign="top" width="30"
                                                style="padding-top:2px;">

                                                <span style="
                                                    color:#2563EB;
                                                    font-size:19px;
                                                ">
                                                    &#9432;
                                                </span>

                                            </td>

                                            <td>
                                                <p style="
                                                    margin:0 0 7px;
                                                    color:#172338;
                                                    font-size:14px;
                                                    font-weight:bold;
                                                ">
                                                    Como confirmar seu e-mail?
                                                </p>

                                                <p style="
                                                    margin:0;
                                                    color:#64748B;
                                                    font-size:13px;
                                                    line-height:1.8;
                                                ">
                                                    Retorne ao aplicativo Ombraven,
                                                    informe o código acima na tela
                                                    de confirmação de e-mail e aguarde
                                                    a validação para concluir seu cadastro.
                                                </p>
                                            </td>
                                        </tr>

                                    </table>

                                    <!-- AVISO DE SEGURANÇA -->
                                    <table width="100%" cellpadding="0"
                                        cellspacing="0" border="0"
                                        role="presentation"
                                        style="
                                            background-color:#FFF8EB;
                                            border-radius:8px;
                                            margin-top:25px;
                                        ">

                                        <tr>
                                            <td style="padding:18px 20px;">

                                                <p style="
                                                    margin:0 0 8px;
                                                    color:#92400E;
                                                    font-size:13px;
                                                    font-weight:bold;
                                                ">
                                                    Atenção: proteja sua conta
                                                </p>

                                                <p style="
                                                    margin:0;
                                                    color:#A16207;
                                                    font-size:12px;
                                                    line-height:1.8;
                                                ">
                                                    Este código é pessoal,
                                                    temporário e pode ser utilizado
                                                    apenas uma vez. Nunca compartilhe
                                                    seu código com outras pessoas,
                                                    inclusive com quem se identificar
                                                    como integrante da equipe Ombraven.
                                                </p>

                                            </td>
                                        </tr>

                                    </table>

                                    <!-- NÃO SOLICITADO -->
                                    <p style="
                                        margin:28px 0 22px;
                                        color:#64748B;
                                        font-size:13px;
                                        line-height:1.8;
                                    ">
                                        <strong style="color:#334155;">
                                            Não foi você?
                                        </strong>
                                        <br>
                                        Se você não realizou esse cadastro
                                        ou não solicitou a confirmação deste
                                        endereço de e-mail, simplesmente ignore
                                        esta mensagem. Nenhuma alteração será
                                        realizada na sua conta.
                                    </p>

                                    <p style="
                                        margin:0;
                                        color:#334155;
                                        font-size:14px;
                                        line-height:1.8;
                                    ">
                                        Atenciosamente,<br>
                                        <strong>Equipe Ombraven</strong>
                                    </p>

                                </td>
                            </tr>

                            <!-- FOOTER -->
                            <tr>
                                <td align="center"
                                    style="
                                        background-color:#F8FAFC;
                                        border-top:1px solid #E8EDF3;
                                        padding:25px 20px;
                                    ">

                                    <p style="
                                        margin:0 0 8px;
                                        color:#334155;
                                        font-size:13px;
                                        font-weight:bold;
                                        letter-spacing:2px;
                                    ">
                                        OMBRAVEN
                                    </p>

                                    <p style="
                                        margin:0;
                                        color:#94A3B8;
                                        font-size:11px;
                                        line-height:1.8;
                                    ">
                                        Tecnologia para evoluir.<br>
                                        © 2026 Ombraven.
                                        Todos os direitos reservados.
                                    </p>

                                </td>
                            </tr>

                        </table>

                    </td>
                </tr>

            </table>

        </body>
        </html>
        """

        try:
                response = requests.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "from": self.remetente,
                        "to": [email_destino],
                        "subject": "Recuperação de senha | Ombraven",
                        "text": texto,
                        "html": html,
                    },
                    timeout=(5, 20),
                )
                response.raise_for_status()

                logger.info("E-mail de comfirmação de email enviado com sucesso.")
                return True

        except requests.RequestException:
                logger.exception("Erro ao enviar e-mail pela API do Resend.")
                return False






         
    #enviará um código para ser inserido na tela de verificação para verificação
    def enviar_email_recuperacao_senha(
        self,
        email_destino: str,
        nome_cliente: str,
        codigo_de_verificacao: str

    ) -> bool:

        nome = escape(nome_cliente.strip() or "Cliente")
        codigo_de_recuperacao = escape(str(codigo_de_verificacao).strip())

        texto = f"""
        Olá, {nome}!

        Recebemos uma solicitação para redefinir a senha da sua conta Ombraven.

        Para continuar, insira o código de verificação abaixo na tela de recuperação de senha do aplicativo:

        {codigo_de_recuperacao}

        Este código é pessoal, temporário e pode ser utilizado apenas uma vez.

        Se você não solicitou a recuperação de senha, ignore esta mensagem. Sua senha atual permanecerá inalterada.

        Atenciosamente,
        Equipe Ombraven

        © 2026 Ombraven. Todos os direitos reservados.
        """.strip()


        html = f"""
        <!DOCTYPE html>
        <html lang="pt-BR">

        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <meta name="color-scheme" content="light">
            <meta name="supported-color-schemes" content="light">

            <title>Recuperação de senha | Ombraven</title>
        </head>

        <body style="
            margin:0;
            padding:0;
            background-color:#F1F4F8;
            font-family:Arial,Helvetica,sans-serif;
            color:#263247;
        ">

            <!-- CONTAINER PRINCIPAL -->
            <table width="100%" cellpadding="0" cellspacing="0" border="0"
                role="presentation"
                style="background-color:#F1F4F8;">

                <tr>
                    <td align="center" style="padding:40px 15px;">

                        <table width="100%" cellpadding="0" cellspacing="0"
                            border="0" role="presentation"
                            style="
                                max-width:560px;
                                background-color:#FFFFFF;
                                border-radius:12px;
                                overflow:hidden;
                            ">

                            <!-- HEADER -->
                            <tr>
                                <td align="center"
                                    style="
                                        background-color:#101827;
                                        padding:35px 20px;
                                    ">

                                    <h1 style="
                                        margin:0;
                                        color:#FFFFFF;
                                        font-size:27px;
                                        font-weight:700;
                                        letter-spacing:4px;
                                    ">
                                        OMBRAVEN
                                    </h1>

                                    <p style="
                                        margin:10px 0 0;
                                        color:#9CAFC5;
                                        font-size:10px;
                                        letter-spacing:2px;
                                    ">
                                        TECNOLOGIA · GESTÃO · INOVAÇÃO
                                    </p>

                                </td>
                            </tr>

                            <!-- CONTEÚDO -->
                            <tr>
                                <td style="padding:40px 35px 35px;">

                                    <!-- IDENTIFICAÇÃO -->
                                    <p style="
                                        margin:0 0 12px;
                                        color:#2563EB;
                                        font-size:11px;
                                        font-weight:bold;
                                        letter-spacing:1.5px;
                                        text-align:center;
                                    ">
                                        SEGURANÇA DA CONTA
                                    </p>

                                    <h2 style="
                                        margin:0 0 25px;
                                        color:#172338;
                                        font-size:25px;
                                        line-height:1.4;
                                        text-align:center;
                                    ">
                                        Redefinição de senha
                                    </h2>

                                    <p style="
                                        margin:0 0 16px;
                                        color:#475569;
                                        font-size:15px;
                                        line-height:1.8;
                                    ">
                                        Olá, <strong>{nome}</strong>!
                                    </p>

                                    <p style="
                                        margin:0 0 18px;
                                        color:#475569;
                                        font-size:15px;
                                        line-height:1.8;
                                    ">
                                        Recebemos uma solicitação para redefinir
                                        a senha da sua conta Ombraven.
                                    </p>

                                    <p style="
                                        margin:0 0 25px;
                                        color:#475569;
                                        font-size:15px;
                                        line-height:1.8;
                                        text-align:center;
                                    ">
                                        Para continuar, insira o código de
                                        verificação abaixo na tela de recuperação
                                        de senha do aplicativo.
                                    </p>

                                    <!-- CÓDIGO DE VERIFICAÇÃO -->
                                    <table width="100%" cellpadding="0"
                                        cellspacing="0" border="0"
                                        role="presentation"
                                        style="
                                            background-color:#F4F7FB;
                                            border:1px solid #E2E8F0;
                                            border-radius:10px;
                                        ">

                                        <tr>
                                            <td align="center"
                                                style="padding:28px 15px;">

                                                <p style="
                                                    margin:0 0 15px;
                                                    color:#64748B;
                                                    font-size:11px;
                                                    font-weight:bold;
                                                    letter-spacing:1.5px;
                                                ">
                                                    SEU CÓDIGO DE RECUPERAÇÃO
                                                </p>

                                                <p style="
                                                    margin:0;
                                                    color:#172338;
                                                    font-family:Arial,Helvetica,sans-serif;
                                                    font-size:32px;
                                                    font-weight:bold;
                                                    letter-spacing:8px;
                                                    line-height:1.5;
                                                ">
                                                    {codigo_de_recuperacao}
                                                </p>

                                                <p style="
                                                    margin:15px 0 0;
                                                    color:#94A3B8;
                                                    font-size:11px;
                                                ">
                                                    Utilize este código no aplicativo.
                                                </p>

                                            </td>
                                        </tr>

                                    </table>

                                    <!-- INSTRUÇÕES -->
                                    <table width="100%" cellpadding="0"
                                        cellspacing="0" border="0"
                                        role="presentation"
                                        style="margin-top:25px;">

                                        <tr>
                                            <td valign="top" width="30"
                                                style="padding-top:2px;">

                                                <span style="
                                                    color:#2563EB;
                                                    font-size:19px;
                                                ">
                                                    &#9432;
                                                </span>

                                            </td>

                                            <td>
                                                <p style="
                                                    margin:0 0 7px;
                                                    color:#172338;
                                                    font-size:14px;
                                                    font-weight:bold;
                                                ">
                                                    Como utilizar o código?
                                                </p>

                                                <p style="
                                                    margin:0;
                                                    color:#64748B;
                                                    font-size:13px;
                                                    line-height:1.8;
                                                ">
                                                    Retorne ao aplicativo Ombraven,
                                                    informe o código acima na tela
                                                    de recuperação de senha e siga
                                                    as instruções para cadastrar
                                                    uma nova senha.
                                                </p>
                                            </td>
                                        </tr>

                                    </table>

                                    <!-- AVISO DE SEGURANÇA -->
                                    <table width="100%" cellpadding="0"
                                        cellspacing="0" border="0"
                                        role="presentation"
                                        style="
                                            background-color:#FFF8EB;
                                            border-radius:8px;
                                            margin-top:25px;
                                        ">

                                        <tr>
                                            <td style="padding:18px 20px;">

                                                <p style="
                                                    margin:0 0 8px;
                                                    color:#92400E;
                                                    font-size:13px;
                                                    font-weight:bold;
                                                ">
                                                    Atenção: proteja sua conta
                                                </p>

                                                <p style="
                                                    margin:0;
                                                    color:#A16207;
                                                    font-size:12px;
                                                    line-height:1.8;
                                                ">
                                                    Este código é pessoal,
                                                    temporário e pode ser utilizado
                                                    apenas uma vez. Nunca compartilhe
                                                    seu código com outras pessoas,
                                                    inclusive com quem se identificar
                                                    como integrante da equipe Ombraven.
                                                </p>

                                            </td>
                                        </tr>

                                    </table>

                                    <!-- NÃO SOLICITADO -->
                                    <p style="
                                        margin:28px 0 22px;
                                        color:#64748B;
                                        font-size:13px;
                                        line-height:1.8;
                                    ">
                                        <strong style="color:#334155;">
                                            Não foi você?
                                        </strong>
                                        <br>
                                        Se você não solicitou a recuperação
                                        de senha, simplesmente ignore este
                                        e-mail. Sua senha atual permanecerá
                                        inalterada.
                                    </p>

                                    <p style="
                                        margin:0;
                                        color:#334155;
                                        font-size:14px;
                                        line-height:1.8;
                                    ">
                                        Atenciosamente,<br>
                                        <strong>Equipe Ombraven</strong>
                                    </p>

                                </td>
                            </tr>

                            <!-- FOOTER -->
                            <tr>
                                <td align="center"
                                    style="
                                        background-color:#F8FAFC;
                                        border-top:1px solid #E8EDF3;
                                        padding:25px 20px;
                                    ">

                                    <p style="
                                        margin:0 0 8px;
                                        color:#334155;
                                        font-size:13px;
                                        font-weight:bold;
                                        letter-spacing:2px;
                                    ">
                                        OMBRAVEN
                                    </p>

                                    <p style="
                                        margin:0;
                                        color:#94A3B8;
                                        font-size:11px;
                                        line-height:1.8;
                                    ">
                                        Tecnologia para evoluir.<br>
                                        © 2026 Ombraven.
                                        Todos os direitos reservados.
                                    </p>

                                </td>
                            </tr>

                        </table>

                    </td>
                </tr>

            </table>

        </body>
        </html>
        """

        try:
                response = requests.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "from": self.remetente,
                        "to": [email_destino],
                        "subject": "Recuperação de senha | Ombraven",
                        "text": texto,
                        "html": html,
                    },
                    timeout=(5, 20),
                )
                response.raise_for_status()

                logger.info("E-mail de comfirmação de email enviado com sucesso.")
                return True

        except requests.RequestException:
                logger.exception("Erro ao enviar e-mail pela API do Resend.")
                return False







    def enviar_email_alteracao_senha(
        self,
        email_destino: str,
        nome_cliente: str
    ) -> bool:

        nome = escape(nome_cliente.strip() or "Cliente")


        texto = f"""
    Olá, {nome_cliente}!

    Informamos que a senha da sua conta Ombraven
    foi alterada com sucesso.

    Esta é uma notificação automática de segurança
    para informar sobre uma mudança nas credenciais
    de acesso à sua conta.

    IMPORTANTE:
    - Sua senha foi atualizada com sucesso.
    - Utilize sua nova senha nos próximos acessos.
    - Nunca compartilhe sua senha com terceiros.

    NÃO FOI VOCÊ?

    Se você não realizou essa alteração, recomendamos
    que entre em contato imediatamente com nossa equipe
    de suporte para proteger sua conta.

    Atenciosamente,
    Equipe Ombraven

    © 2026 Ombraven. Todos os direitos reservados.
            """.strip()
        

        # Versão HTML
        html = f"""
        <!DOCTYPE html>
        <html lang="pt-BR">

        <head>
            <meta charset="UTF-8">
            <meta name="viewport"
                content="width=device-width, initial-scale=1.0">
            <meta name="color-scheme" content="light">
            <title>Alteração de senha | Ombraven</title>
        </head>

        <body style="
            margin:0;
            padding:0;
            background:#F3F5F9;
            font-family:Arial,Helvetica,sans-serif;
            color:#263247;
        ">

        <table width="100%" cellpadding="0"
            cellspacing="0" border="0"
            style="background:#F3F5F9;">

            <tr>
                <td align="center" style="padding:40px 15px;">

                    <table width="600" cellpadding="0"
                        cellspacing="0" border="0"
                        style="
                            max-width:600px;
                            width:100%;
                            background:#FFFFFF;
                            border-radius:12px;
                            overflow:hidden;
                        ">

                        <!-- HEADER -->
                        <tr>
                            <td align="center"
                                style="
                                    background:#101827;
                                    padding:35px 20px;
                                ">

                                <h1 style="
                                    margin:0;
                                    color:#FFFFFF;
                                    font-size:28px;
                                    letter-spacing:3px;
                                ">
                                    OMBRAVEN
                                </h1>

                                <p style="
                                    margin:10px 0 0;
                                    color:#A8B5C7;
                                    font-size:11px;
                                    letter-spacing:2px;
                                ">
                                    TECNOLOGIA · GESTÃO · INOVAÇÃO
                                </p>

                            </td>
                        </tr>

                        <!-- CONTENT -->
                        <tr>
                            <td style="padding:40px 35px;">

                                <!-- ÍCONE -->
                                <div style="
                                    text-align:center;
                                    margin-bottom:25px;
                                ">

                                    <div style="
                                        display:inline-block;
                                        background:#E8F7EE;
                                        border-radius:50%;
                                        padding:20px;
                                        font-size:30px;
                                    ">
                                        🛡️
                                    </div>

                                    <p style="
                                        color:#16A34A;
                                        font-size:11px;
                                        font-weight:bold;
                                        letter-spacing:1px;
                                    ">
                                        NOTIFICAÇÃO DE SEGURANÇA
                                    </p>

                                </div>

                                <h2 style="
                                    color:#172338;
                                    font-size:26px;
                                    line-height:1.4;
                                    text-align:center;
                                    margin:0 0 25px;
                                ">
                                    Sua senha foi
                                    alterada com sucesso!
                                </h2>

                                <p style="
                                    color:#475569;
                                    font-size:15px;
                                    line-height:1.8;
                                ">
                                    Olá, <strong>{nome}</strong>!
                                </p>

                                <p style="
                                    color:#475569;
                                    font-size:15px;
                                    line-height:1.8;
                                ">
                                    Informamos que a senha da sua conta
                                    Ombraven foi alterada com sucesso.
                                </p>

                                <p style="
                                    color:#475569;
                                    font-size:15px;
                                    line-height:1.8;
                                ">
                                    Esta mensagem é uma notificação
                                    automática de segurança para manter
                                    você informado sobre alterações
                                    importantes realizadas em sua conta.
                                </p>

                                <!-- CONFIRMAÇÃO -->
                                <table width="100%" cellpadding="0"
                                    cellspacing="0" border="0"
                                    style="
                                        background:#F0FDF4;
                                        border:1px solid #DCFCE7;
                                        border-radius:8px;
                                        margin:25px 0;
                                    ">

                                    <tr>
                                        <td style="padding:20px;">

                                            <p style="
                                                color:#166534;
                                                font-size:14px;
                                                font-weight:bold;
                                                margin:0 0 12px;
                                            ">
                                                ✓ Alteração confirmada
                                            </p>

                                            <p style="
                                                color:#475569;
                                                font-size:13px;
                                                line-height:1.8;
                                                margin:0;
                                            ">
                                                Sua senha foi atualizada.
                                                A partir de agora, utilize
                                                sua nova senha para acessar
                                                a plataforma Ombraven.
                                            </p>

                                        </td>
                                    </tr>

                                </table>

                                <!-- ALERTA DE SEGURANÇA -->
                                <table width="100%" cellpadding="0"
                                    cellspacing="0" border="0"
                                    style="
                                        background:#FFF7ED;
                                        border:1px solid #FED7AA;
                                        border-radius:8px;
                                        margin:25px 0;
                                    ">

                                    <tr>
                                        <td style="padding:20px;">

                                            <p style="
                                                color:#C2410C;
                                                font-size:14px;
                                                font-weight:bold;
                                                margin:0 0 12px;
                                            ">
                                                ⚠️ Não foi você?
                                            </p>

                                            <p style="
                                                color:#7C2D12;
                                                font-size:13px;
                                                line-height:1.8;
                                                margin:0;
                                            ">
                                                Se você não realizou essa
                                                alteração, sua conta pode
                                                estar em risco.
                                                Entre em contato imediatamente
                                                com nossa equipe de suporte
                                                para receber orientações
                                                e proteger seu acesso.
                                            </p>

                                        </td>
                                    </tr>

                                </table>

                                <p style="
                                    color:#64748B;
                                    font-size:13px;
                                    line-height:1.8;
                                ">
                                    <strong>Recomendação de segurança:</strong><br>
                                    Nunca compartilhe sua senha,
                                    evite utilizar a mesma senha em
                                    diferentes plataformas e mantenha
                                    suas credenciais protegidas.
                                </p>

                                <p style="
                                    color:#263247;
                                    font-size:14px;
                                    line-height:1.7;
                                    margin-top:30px;
                                ">
                                    Atenciosamente,<br>
                                    <strong>Equipe Ombraven</strong>
                                </p>

                            </td>
                        </tr>

                        <!-- FOOTER -->
                        <tr>
                            <td align="center"
                                style="
                                    background:#F8FAFC;
                                    padding:25px 20px;
                                    border-top:1px solid #E8EDF3;
                                ">

                                <p style="
                                    color:#64748B;
                                    font-size:12px;
                                ">
                                    <strong>OMBRAVEN</strong>
                                </p>

                                <p style="
                                    color:#94A3B8;
                                    font-size:11px;
                                    line-height:1.8;
                                ">
                                    Tecnologia para evoluir.<br>
                                    © 2026 Ombraven.
                                    Todos os direitos reservados.
                                </p>

                            </td>
                        </tr>

                    </table>

                </td>
            </tr>

        </table>

        </body>
        </html>
        """
        try:
                response = requests.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "from": self.remetente,
                        "to": [email_destino],
                        "subject": "Recuperação de senha | Ombraven",
                        "text": texto,
                        "html": html,
                    },
                    timeout=(5, 20),
                )
                response.raise_for_status()

                logger.info("E-mail de alteração de senha enviado com sucesso.")
                return True

        except requests.RequestException:
                logger.exception("Erro ao enviar e-mail pela API do Resend.")
                return False





    def enviar_email_atualizacao_conta(
        self,
        email_destino: str,
        nome_cliente: str,
        descricao_alteracao: str = "Informações cadastrais da sua conta"
    ) -> bool:

        nome = escape(nome_cliente.strip() or "Cliente")

        alteracao = escape(
            descricao_alteracao.strip() or
            "Informações cadastrais da sua conta"
        )

        msg = EmailMessage()

        msg["Subject"] = "Atualização de conta | Ombraven"
        msg["From"] = formataddr(
            ("Ombraven", self.remetente)
        )
        msg["To"] = email_destino

        # Versão texto puro
        msg.set_content(
            f"""
    Olá, {nome_cliente}!

    Informamos que houve uma atualização importante
    nas informações da sua conta Ombraven.

    ALTERAÇÃO REALIZADA:
    {descricao_alteracao}

    Essa notificação é enviada para manter você
    informado sobre mudanças realizadas em sua conta.

    IMPORTANTE:
    - Mantenha seus dados sempre atualizados.
    - Verifique se as informações estão corretas.
    - Nunca compartilhe suas credenciais de acesso.

    NÃO FOI VOCÊ?

    Se você não realizou ou não reconhece essa
    alteração, entre em contato com nossa equipe
    de suporte para verificar a segurança da sua conta.

    Atenciosamente,
    Equipe Ombraven

    © 2026 Ombraven. Todos os direitos reservados.
            """.strip()
        )

        # Versão HTML
        html = f"""
        <!DOCTYPE html>
        <html lang="pt-BR">

        <head>
            <meta charset="UTF-8">

            <meta name="viewport"
                content="width=device-width, initial-scale=1.0">

            <meta name="color-scheme" content="light">

            <title>Atualização de conta | Ombraven</title>
        </head>

        <body style="
            margin:0;
            padding:0;
            background:#F3F5F9;
            font-family:Arial,Helvetica,sans-serif;
            color:#263247;
        ">

        <table width="100%" cellpadding="0"
            cellspacing="0" border="0"
            style="background:#F3F5F9;">

            <tr>
                <td align="center" style="padding:40px 15px;">

                    <table width="600" cellpadding="0"
                        cellspacing="0" border="0"
                        style="
                            max-width:600px;
                            width:100%;
                            background:#FFFFFF;
                            border-radius:12px;
                            overflow:hidden;
                        ">

                        <!-- HEADER -->
                        <tr>
                            <td align="center"
                                style="
                                    background:#101827;
                                    padding:35px 20px;
                                ">

                                <h1 style="
                                    margin:0;
                                    color:#FFFFFF;
                                    font-size:28px;
                                    letter-spacing:3px;
                                ">
                                    OMBRAVEN
                                </h1>

                                <p style="
                                    margin:10px 0 0;
                                    color:#A8B5C7;
                                    font-size:11px;
                                    letter-spacing:2px;
                                ">
                                    TECNOLOGIA · GESTÃO · INOVAÇÃO
                                </p>

                            </td>
                        </tr>

                        <!-- CONTENT -->
                        <tr>
                            <td style="padding:40px 35px;">

                                <!-- ÍCONE -->
                                <div style="
                                    text-align:center;
                                    margin-bottom:25px;
                                ">

                                    <div style="
                                        display:inline-block;
                                        background:#EAF2FF;
                                        border-radius:50%;
                                        padding:20px;
                                        font-size:30px;
                                    ">
                                        📋
                                    </div>

                                    <p style="
                                        color:#2563EB;
                                        font-size:11px;
                                        font-weight:bold;
                                        letter-spacing:1px;
                                    ">
                                        NOTIFICAÇÃO DE CONTA
                                    </p>

                                </div>

                                <h2 style="
                                    color:#172338;
                                    font-size:26px;
                                    line-height:1.4;
                                    text-align:center;
                                    margin:0 0 25px;
                                ">
                                    Suas informações
                                    foram atualizadas!
                                </h2>

                                <p style="
                                    color:#475569;
                                    font-size:15px;
                                    line-height:1.8;
                                ">
                                    Olá, <strong>{nome}</strong>!
                                </p>

                                <p style="
                                    color:#475569;
                                    font-size:15px;
                                    line-height:1.8;
                                ">
                                    Informamos que houve uma atualização
                                    importante nas informações da sua
                                    conta Ombraven.
                                </p>

                                <p style="
                                    color:#475569;
                                    font-size:15px;
                                    line-height:1.8;
                                ">
                                    Nosso objetivo é manter você informado
                                    sobre alterações realizadas em seus
                                    dados e configurações.
                                </p>

                                <!-- ALTERAÇÃO REALIZADA -->
                                <table width="100%" cellpadding="0"
                                    cellspacing="0" border="0"
                                    style="
                                        background:#F3F6FA;
                                        border-radius:8px;
                                        margin:25px 0;
                                    ">

                                    <tr>
                                        <td style="padding:22px;">

                                            <p style="
                                                color:#172338;
                                                font-size:14px;
                                                font-weight:bold;
                                                margin:0 0 15px;
                                            ">
                                                📌 Alteração realizada
                                            </p>

                                            <p style="
                                                color:#475569;
                                                font-size:14px;
                                                line-height:1.8;
                                                margin:0;
                                            ">
                                                {alteracao}
                                            </p>

                                        </td>
                                    </tr>

                                </table>

                                <!-- INFORMAÇÃO -->
                                <table width="100%" cellpadding="0"
                                    cellspacing="0" border="0"
                                    style="
                                        background:#EFF6FF;
                                        border:1px solid #DBEAFE;
                                        border-radius:8px;
                                        margin:25px 0;
                                    ">

                                    <tr>
                                        <td style="padding:20px;">

                                            <p style="
                                                color:#1D4ED8;
                                                font-size:14px;
                                                font-weight:bold;
                                                margin:0 0 12px;
                                            ">
                                                ℹ️ Mantenha sua conta atualizada
                                            </p>

                                            <p style="
                                                color:#475569;
                                                font-size:13px;
                                                line-height:1.8;
                                                margin:0;
                                            ">
                                                Confira se as informações
                                                cadastradas estão corretas.
                                                Manter seus dados atualizados
                                                contribui para a segurança
                                                e o bom funcionamento
                                                da sua conta.
                                            </p>

                                        </td>
                                    </tr>

                                </table>

                                <!-- ALERTA -->
                                <table width="100%" cellpadding="0"
                                    cellspacing="0" border="0"
                                    style="
                                        background:#FFF7ED;
                                        border:1px solid #FED7AA;
                                        border-radius:8px;
                                        margin:25px 0;
                                    ">

                                    <tr>
                                        <td style="padding:20px;">

                                            <p style="
                                                color:#C2410C;
                                                font-size:14px;
                                                font-weight:bold;
                                                margin:0 0 12px;
                                            ">
                                                ⚠️ Não reconhece essa alteração?
                                            </p>

                                            <p style="
                                                color:#7C2D12;
                                                font-size:13px;
                                                line-height:1.8;
                                                margin:0;
                                            ">
                                                Se você não realizou essa
                                                atualização, entre em contato
                                                com nossa equipe de suporte
                                                para verificar o ocorrido
                                                e proteger sua conta.
                                            </p>

                                        </td>
                                    </tr>

                                </table>

                                <p style="
                                    color:#263247;
                                    font-size:14px;
                                    line-height:1.7;
                                    margin-top:30px;
                                ">
                                    Agradecemos por confiar em nossos
                                    serviços.
                                </p>

                                <p style="
                                    color:#263247;
                                    font-size:14px;
                                    line-height:1.7;
                                ">
                                    Atenciosamente,<br>
                                    <strong>Equipe Ombraven</strong>
                                </p>

                            </td>
                        </tr>

                        <!-- FOOTER -->
                        <tr>
                            <td align="center"
                                style="
                                    background:#F8FAFC;
                                    padding:25px 20px;
                                    border-top:1px solid #E8EDF3;
                                ">

                                <p style="
                                    color:#64748B;
                                    font-size:12px;
                                ">
                                    <strong>OMBRAVEN</strong>
                                </p>

                                <p style="
                                    color:#94A3B8;
                                    font-size:11px;
                                    line-height:1.8;
                                ">
                                    Tecnologia para evoluir.<br>
                                    © 2026 Ombraven.
                                    Todos os direitos reservados.
                                </p>

                            </td>
                        </tr>

                    </table>

                </td>
            </tr>

        </table>

        </body>
        </html>
        """

        msg.add_alternative(
            html,
            subtype="html"
        )

        try:
            with smtplib.SMTP_SSL(
                self.smtp_server,
                self.smtp_port,
                timeout=20
            ) as server:

                server.login(
                    self.remetente,
                    self.senha_remetente
                )

                server.send_message(msg)

            logger.info(
                "Notificação de atualização de conta enviada."
            )

            return True

        except (smtplib.SMTPException, OSError):

            logger.exception(
                "Erro ao enviar notificação de atualização de conta."
            )

            return False

email_client = ResendEmailClient()
