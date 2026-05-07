import discord
from discord.ext import commands
from discord import app_commands
import sqlite3
import random

TOKEN = "MTUwMTcyNzgzODAyMDMwOTE3Mw.GTCxPO.pew1jIdVEatqK22KX_6l-mjtPC26AVslhW9gfE"
ID_DO_SERVIDOR = 1501352194568356012

# ==========================================
# BANCO DE DADOS
# ==========================================

conn = sqlite3.connect("economia.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    user_id INTEGER PRIMARY KEY,
    dinheiro INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS apostas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    aposta TEXT,
    valor INTEGER
)
""")

conn.commit()

# ==========================================
# BOT
# ==========================================

intents = discord.Intents.default()
intents.message_content = True


class MeuBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix="!",
            intents=intents
        )

    async def setup_hook(self):
        guild = discord.Object(id=ID_DO_SERVIDOR)

        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)

        print("Comandos sincronizados.")


bot = MeuBot()

# ==========================================
# SISTEMA DE INSETOS
# ==========================================

MOEDAS = {
    "Abelha": 1,
    "Cupim": 5,
    "Libelula": 10,
    "Aranha": 20,
    "Grilo": 50,
    "Bezouro": 100
}

# ==========================================
# FUNÇÕES
# ==========================================

def criar_usuario(user_id):
    cursor.execute(
        "SELECT * FROM usuarios WHERE user_id = ?",
        (user_id,)
    )

    usuario = cursor.fetchone()

    if usuario is None:
        cursor.execute(
            "INSERT INTO usuarios (user_id, dinheiro) VALUES (?, ?)",
            (user_id, 0)
        )

        conn.commit()


def pegar_saldo(user_id):
    criar_usuario(user_id)

    cursor.execute(
        "SELECT dinheiro FROM usuarios WHERE user_id = ?",
        (user_id,)
    )

    saldo = cursor.fetchone()[0]
    return saldo


def adicionar_dinheiro(user_id, valor):
    criar_usuario(user_id)

    cursor.execute(
        "UPDATE usuarios SET dinheiro = dinheiro + ? WHERE user_id = ?",
        (valor, user_id)
    )

    conn.commit()


def remover_dinheiro(user_id, valor):
    criar_usuario(user_id)

    cursor.execute(
        "UPDATE usuarios SET dinheiro = dinheiro - ? WHERE user_id = ?",
        (valor, user_id)
    )

    conn.commit()

# ==========================================
# EVENTOS
# ==========================================

@bot.event
async def on_ready():
    print(f"Bot online como {bot.user}")

# ==========================================
# SALDO
# ==========================================

@bot.tree.command(
    name="saldo",
    description="Veja seu saldo",
    guild=discord.Object(id=ID_DO_SERVIDOR)
)
async def saldo(interaction: discord.Interaction):

    saldo_usuario = pegar_saldo(interaction.user.id)

    embed = discord.Embed(
        title="🪲 Carteira de Insetos",
        description=f"Você possui **{saldo_usuario} pontos de insetos**"
    )

    await interaction.response.send_message(embed=embed)

# ==========================================
# TRABALHAR
# ==========================================

@bot.tree.command(
    name="trabalhar",
    description="Ganhe insetos",
    guild=discord.Object(id=ID_DO_SERVIDOR)
)
async def trabalhar(interaction: discord.Interaction):

    nome_inseto = random.choice(list(MOEDAS.keys()))
    valor = MOEDAS[nome_inseto]

    adicionar_dinheiro(interaction.user.id, valor)

    embed = discord.Embed(
        title="🪲 Trabalho",
        description=(
            f"Você trabalhou e ganhou "
            f"**1x {nome_inseto}** "
            f"(valor: {valor})"
        )
    )

    await interaction.response.send_message(embed=embed)

# ==========================================
# ADICIONAR
# ==========================================

@bot.tree.command(
    name="adicionar",
    description="Adicionar insetos a um usuário",
    guild=discord.Object(id=ID_DO_SERVIDOR)
)
@app_commands.describe(
    membro="Usuário que receberá",
    nota="Tipo de inseto"
)
@app_commands.choices(nota=[
    app_commands.Choice(name="Abelha", value=1),
    app_commands.Choice(name="Cupim", value=5),
    app_commands.Choice(name="Libelula", value=10),
    app_commands.Choice(name="Aranha", value=20),
    app_commands.Choice(name="Grilo", value=50),
    app_commands.Choice(name="Bezouro", value=100),
])
async def adicionar(
    interaction: discord.Interaction,
    membro: discord.Member,
    nota: app_commands.Choice[int]
):

    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "Você não possui permissão seu bobao.",
            ephemeral=True
        )
        return

    adicionar_dinheiro(membro.id, nota.value)

    embed = discord.Embed(
        title="🪲 Inseto Adicionado",
        description=(
            f"{membro.mention} recebeu "
            f"**1x {nota.name}**"
        )
    )

    await interaction.response.send_message(embed=embed)

# ==========================================
# REMOVER
# ==========================================

@bot.tree.command(
    name="remover",
    description="Remover insetos de um usuário",
    guild=discord.Object(id=ID_DO_SERVIDOR)
)
@app_commands.describe(
    membro="Usuário",
    nota="Tipo de inseto"
)
@app_commands.choices(nota=[
    app_commands.Choice(name="Abelha", value=1),
    app_commands.Choice(name="Cupim", value=5),
    app_commands.Choice(name="Libelula", value=10),
    app_commands.Choice(name="Aranha", value=20),
    app_commands.Choice(name="Grilo", value=50),
    app_commands.Choice(name="Bezouro", value=100),
])
async def remover(
    interaction: discord.Interaction,
    membro: discord.Member,
    nota: app_commands.Choice[int]
):

    if saldo < nota.value:
        await interaction.response.send_message(
            "O usuário não possui insetos suficientes.",
            ephemeral=True
        )
        return

    remover_dinheiro(membro.id, nota.value)

    embed = discord.Embed(
        title="🪲 Inseto Removido",
        description=(
            f"Foram removidos "
            f"**1x {nota.name}** "
            f"de {membro.mention}"
        )
    )

    await interaction.response.send_message(embed=embed)

# ==========================================
# PIX
# ==========================================

@bot.tree.command(
    name="pix",
    description="Enviar insetos",
    guild=discord.Object(id=ID_DO_SERVIDOR)
)
@app_commands.describe(
    membro="Quem vai receber",
    nota="Inseto enviado"
)
@app_commands.choices(nota=[
    app_commands.Choice(name="Abelha", value=1),
    app_commands.Choice(name="Cupim", value=5),
    app_commands.Choice(name="Libelula", value=10),
    app_commands.Choice(name="Aranha", value=20),
    app_commands.Choice(name="Grilo", value=50),
    app_commands.Choice(name="Bezouro", value=100),
])
async def pix(
    interaction: discord.Interaction,
    membro: discord.Member,
    nota: app_commands.Choice[int]
):

    saldo = pegar_saldo(interaction.user.id)

    if saldo < nota.value:
        await interaction.response.send_message(
            "Você não possui insetos suficientes.",
            ephemeral=True
        )
        return

    remover_dinheiro(interaction.user.id, nota.value)
    adicionar_dinheiro(membro.id, nota.value)

    embed = discord.Embed(
        title="🪲 Transferência",
        description=(
            f"{interaction.user.mention} enviou "
            f"**1x {nota.name}** "
            f"para {membro.mention}"
        )
    )

    await interaction.response.send_message(embed=embed)

# ==========================================
# APOSTAR
# ==========================================

@bot.tree.command(
    name="apostar",
    description="Faça uma aposta",
    guild=discord.Object(id=ID_DO_SERVIDOR)
)
@app_commands.describe(
    aposta="Nome da aposta",
    nota="Inseto apostado"
)
@app_commands.choices(nota=[
    app_commands.Choice(name="Abelha", value=1),
    app_commands.Choice(name="Cupim", value=5),
    app_commands.Choice(name="Libelula", value=10),
    app_commands.Choice(name="Aranha", value=20),
    app_commands.Choice(name="Grilo", value=50),
    app_commands.Choice(name="Bezouro", value=100),
])
async def apostar(
    interaction: discord.Interaction,
    aposta: str,
    nota: app_commands.Choice[int]
):

    saldo = pegar_saldo(interaction.user.id)

    if saldo < nota.value:
        await interaction.response.send_message(
            "Você não possui insetos suficientes, seu pobre.",
            ephemeral=True
        )
        return

    remover_dinheiro(interaction.user.id, nota.value)

    cursor.execute(
        "INSERT INTO apostas (user_id, aposta, valor) VALUES (?, ?, ?)",
        (interaction.user.id, aposta, nota.value)
    )

    conn.commit()

    embed = discord.Embed(
        title="🎲 Aposta Realizada (orgulho do oliver)",
        description=(
            f"Você apostou em **{aposta}** usando "
            f"**1x {nota.name}**"
        )
    )

    await interaction.response.send_message(embed=embed)

# ==========================================
# MINHAS APOSTAS
# ==========================================

@bot.tree.command(
    name="minhasapostas",
    description="Veja suas apostas",
    guild=discord.Object(id=ID_DO_SERVIDOR)
)
async def minhasapostas(interaction: discord.Interaction):

    cursor.execute(
        "SELECT aposta, valor FROM apostas WHERE user_id = ?",
        (interaction.user.id,)
    )

    resultados = cursor.fetchall()

    if len(resultados) == 0:
        await interaction.response.send_message(
            "Você não possui apostas.",
            ephemeral=True
        )
        return

    texto = ""

    for aposta, valor in resultados:
        texto += f"🎲 {aposta} - {valor} pontos\n"

    embed = discord.Embed(
        title="📜 Suas Apostas",
        description=texto
    )

    await interaction.response.send_message(embed=embed)

# ==========================================
# RANKING
# ==========================================

@bot.tree.command(
    name="ranking",
    description="Ranking dos mais ricos",
    guild=discord.Object(id=ID_DO_SERVIDOR)
)
async def ranking(interaction: discord.Interaction):

    cursor.execute("""
    SELECT user_id, dinheiro
    FROM usuarios
    ORDER BY dinheiro DESC
    LIMIT 10
    """)

    resultados = cursor.fetchall()

    texto = ""

    for posicao, (user_id, dinheiro) in enumerate(resultados, start=1):

        usuario = await bot.fetch_user(user_id)

        texto += (
            f"**{posicao}.** "
            f"{usuario.name} - "
            f"{dinheiro} pontos\n"
        )

    embed = discord.Embed(
        title="🏆 Ranking dos Insetos",
        description=texto
    )

    await interaction.response.send_message(embed=embed)
    
    
    # ==========================================
# OLIVER
# ==========================================

@bot.tree.command(
    name="oliver",
    description="Mensagem do Oliver",
    guild=discord.Object(id=ID_DO_SERVIDOR)
)
async def oliver(interaction: discord.Interaction):

    texto = (
        "Todos seguindo o honrado legado de Oliver."
    )

    embed = discord.Embed(
        title="🎲 Oliver",
        description=texto
    )

    await interaction.response.send_message(embed=embed)

# ==========================================
# INICIAR BOT
# ==========================================

bot.run(TOKEN)