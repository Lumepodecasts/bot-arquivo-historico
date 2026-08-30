import telebot
import sqlite3
from datetime import datetime

TOKEN = "5814154104:AAFS796Uk4AP8qRVpSRM_XCZjYHet-xbd48"
bot = telebot.TeleBot(TOKEN)

ARQUIVO_BANCO = "dados.db"

def conectar():
    conn = sqlite3.connect(ARQUIVO_BANCO)
    conn.row_factory = sqlite3.Row
    return conn

def criar_tabelas():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS registros (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        descricao TEXT,
        data_evento TEXT,
        resumo_ia TEXT,
        palavras_chave TEXT,
        fonte_oficial TEXT,
        tipo_arquivo TEXT,
        link_referencia TEXT,
        confiavel INTEGER DEFAULT 5,
        criado_em TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.commit()
    conn.close()

def cadastrar_registro(titulo, descricao="", data_evento="", resumo_ia="",
                        palavras_chave="", fonte_oficial="", tipo_arquivo="",
                        link_referencia="", confiavel=5):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO registros (titulo, descricao, data_evento, resumo_ia,
            palavras_chave, fonte_oficial, tipo_arquivo, link_referencia, confiavel)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (titulo, descricao, data_evento, resumo_ia,
          palavras_chave, fonte_oficial, tipo_arquivo, link_referencia, confiavel))
    conn.commit()
    novo_id = cursor.lastrowid
    conn.close()
    return novo_id

def listar_todos(limite=50):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM registros ORDER BY data_evento DESC, id DESC LIMIT ?", (limite,))
    regs = cursor.fetchall()
    conn.close()
    return regs

def buscar_por_palavra(termo):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM registros
        WHERE titulo LIKE ? OR descricao LIKE ? OR resumo_ia LIKE ?
           OR palavras_chave LIKE ? OR fonte_oficial LIKE ?
        ORDER BY data_evento DESC
    """, (f"%{termo}%", f"%{termo}%", f"%{termo}%", f"%{termo}%", f"%{termo}%"))
    regs = cursor.fetchall()
    conn.close()
    return regs

def buscar_por_data(data):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM registros WHERE data_evento = ? ORDER BY titulo", (data,))
    regs = cursor.fetchall()
    conn.close()
    return regs

def total_registros():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM registros")
    total = cursor.fetchone()[0]
    conn.close()
    return total

def apagar_registro(id_registro):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM registros WHERE id = ?", (id_registro,))
    conn.commit()
    conn.close()
    return cursor.rowcount

@bot.message_handler(commands=['start', 'iniciar'])
def cmd_iniciar(msg):
    total = total_registros()
    bot.reply_to(msg, f"""📜 **ARQUIVO HISTÓRICO DO BRASIL** ☁️

✅ Bot **@Zoompbot** funcionando!
📚 Total de registros: {total}

Comandos:
/cadastrar Título | Descrição | DD/MM/AAAA | Palavras | Fonte | Tipo | Link
/listar → Ver todos os registros
/buscar palavra → Buscar por termo
/data DD/MM/AAAA → Buscar por data exata
/apagar ID → Apagar registro por ID
/ajuda → Ver ajuda completa
""", parse_mode='Markdown')

@bot.message_handler(commands=['ajuda'])
def cmd_ajuda(msg):
    bot.reply_to(msg, """📖 **AJUDA COMPLETA**

📌 Cadastrar registro:
/cadastrar Título | Descrição | Data | Palavras-chave | Fonte | Tipo | Link

📌 Exemplo prático:
/cadastrar Constituição Federal | Lei maior do Brasil | 05/10/1988 | brasil,lei,constituição | Palácio do Planalto | PDF | https://www.planalto.gov.br

📌 Outros comandos:
/listar → Últimos registros cadastrados
/buscar palavra → Buscar por qualquer termo
/data DD/MM/AAAA → Ver registros de uma data
/apagar 1 → Apagar registro de ID 1
""", parse_mode='Markdown')

@bot.message_handler(commands=['cadastrar'])
def cmd_cadastrar(msg):
    texto = msg.text.replace('/cadastrar', '').strip()
    if not texto:
        bot.reply_to(msg, """⚠️ Use assim:

/cadastrar Título | Descrição | Data | Palavras | Fonte | Tipo | Link

Exemplo:
/cadastrar Descobrimento do Brasil | Chegada dos portugueses | 22/04/1500 | brasil,portugal | História Oficial | Texto | https://exemplo.com
""")
        return

    partes = [p.strip() for p in texto.split('|')]
    titulo = partes[0] if len(partes) > 0 else ""
    desc = partes[1] if len(partes) > 1 else ""
    data = partes[2] if len(partes) > 2 else ""
    tags = partes[3] if len(partes) > 3 else ""
    fonte = partes[4] if len(partes) > 4 else ""
    tipo_arq = partes[5] if len(partes) > 5 else ""
    link = partes[6] if len(partes) > 6 else ""

    if not titulo:
        bot.reply_to(msg, "❌ O TÍTULO é obrigatório!")
        return

    novo_id = cadastrar_registro(titulo, desc, data, "", tags, fonte, tipo_arq, link)
    bot.reply_to(msg, f"""✅ **CADASTRADO COM SUCESSO!** 🆔 {novo_id}

📌 {titulo}
📅 {data or "Não informada"}
📝 {desc or "Sem descrição"}
🏷️ {tags or "Sem palavras-chave"}
📌 Fonte: {fonte or "Não informada"}
📄 Tipo: {tipo_arq or "Não informado"}
🔗 Link: {link or "Não informado"}
""", parse_mode='Markdown')

@bot.message_handler(commands=['listar'])
def cmd_listar(msg):
    regs = listar_todos(20)
    if not regs:
        bot.reply_to(msg, "📭 Nenhum registro cadastrado ainda!")
        return
    txt = "📋 **Últimos registros cadastrados:**\n\n"
    for r in regs:
        txt += f"🆔 {r['id']} | 📌 {r['titulo']}\n"
        txt += f"📅 {r['data_evento'] or 'Sem data'}\n"
        if r['fonte_oficial']: txt += f"📌 Fonte: {r['fonte_oficial']}\n"
        if r['link_referencia']: txt += f"🔗 {r['link_referencia']}\n"
        txt += "────────────────────\n"
    bot.reply_to(msg, txt, parse_mode='Markdown')

@bot.message_handler(commands=['buscar'])
def cmd_buscar(msg):
    termo = msg.text.replace('/buscar', '').strip()
    if not termo:
        bot.reply_to(msg, "❌ Digite: /buscar palavra-chave")
        return
    regs = buscar_por_palavra(termo)
    if not regs:
        bot.reply_to(msg, f"🔍 Nenhum resultado encontrado para: **{termo}**", parse_mode='Markdown')
        return
    txt = f"🔍 **Resultados para: {termo}**\n\n"
    for r in regs:
        txt += f"🆔 {r['id']} | 📌 {r['titulo']}\n"
        txt += f"📅 {r['data_evento'] or 'Sem data'}\n"
        if r['fonte_oficial']: txt += f"📌 Fonte: {r['fonte_oficial']}\n"
        txt += "────────────────────\n"
    bot.reply_to(msg, txt, parse_mode='Markdown')

@bot.message_handler(commands=['data'])
def cmd_data(msg):
    data = msg.text.replace('/data', '').strip()
    if not data:
        bot.reply_to(msg, "❌ Digite: /data DD/MM/AAAA\nExemplo: /data 05/10/1988")
        return
    regs = buscar_por_data(data)
    if not regs:
        bot.reply_to(msg, f"📭 Nenhum registro encontrado em **{data}**", parse_mode='Markdown')
        return
    txt = f"📅 **Registros em {data}:**\n\n"
    for r in regs:
        txt += f"🆔 {r['id']} | 📌 {r['titulo']}\n"
        if r['fonte_oficial']: txt += f"📌 Fonte: {r['fonte_oficial']}\n"
        txt += "────────────────────\n"
    bot.reply_to(msg, txt, parse_mode='Markdown')

@bot.message_handler(commands=['apagar'])
def cmd_apagar(msg):
    texto = msg.text.replace('/apagar', '').strip()
    if not texto.isdigit():
        bot.reply_to(msg, "❌ Use: /apagar 1 (digite o número do ID)")
        return
    id_reg = int(texto)
    if apagar_registro(id_reg):
        bot.reply_to(msg, f"✅ Registro 🆔 **{id_reg}** APAGADO COM SUCESSO!", parse_mode='Markdown')
    else:
        bot.reply_to(msg, f"❌ Registro 🆔 **{id_reg}** NÃO existe!", parse_mode='Markdown')

if __name__ == "__main__":
    criar_tabelas()
    print("☁️ BOT @Zoompbot INICIADO NA NUVEM! Aguardando comandos...")
    bot.infinity_polling()
