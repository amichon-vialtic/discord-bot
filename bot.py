import discord
from discord.ext import commands
import random, json, requests, os

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

punchlines = [
    "Keep calm and code on 💻",
    "RTFM is love ❤️",
    "Qui veut un café ☕ ?",
    "La prod est down… mais c'est vendredi ! 🐞",
]

quiz_questions = [
    {"question": "Quel est le langage le plus utilisé sur GitHub en 2024 ?", "answer": "JavaScript"},
    {"question": "HTTP 418 correspond à quoi ?", "answer": "I'm a teapot"},
    {"question": "Complexité moyenne du tri rapide ?", "answer": "O(n log n)"},
]

SCORES_FILE = "scores.json"

def load_scores():
    if os.path.exists(SCORES_FILE):
        with open(SCORES_FILE, "r") as f:
            return json.load(f)
    return {}

def save_scores(scores):
    with open(SCORES_FILE, "w") as f:
        json.dump(scores, f)

@bot.event
async def on_ready():
    print(f"{bot.user} est connecté !")

@bot.command()
async def punchline(ctx):
    await ctx.send(random.choice(punchlines))

@bot.command()
async def quiz(ctx):
    q = random.choice(quiz_questions)
    await ctx.send(f"📝 {q['question']}")

    def check(m):
        return m.channel == ctx.channel and not m.author.bot

    try:
        msg = await bot.wait_for("message", check=check, timeout=15)
        if msg.content.lower() == q['answer'].lower():
            scores = load_scores()
            scores[str(msg.author)] = scores.get(str(msg.author), 0) + 1
            save_scores(scores)
            await ctx.send(f"✅ Bravo {msg.author.mention}, bonne réponse ! (+1 point)")
        else:
            await ctx.send(f"❌ Mauvaise réponse. C'était : **{q['answer']}**")
    except:
        await ctx.send("⏳ Temps écoulé !")

@bot.command()
async def leaderboard(ctx):
    scores = load_scores()
    if not scores:
        await ctx.send("📊 Aucun score pour l'instant.")
        return
    classement = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    text = "\n".join([f"{i+1}. {name} — {pts} pts" for i,(name,pts) in enumerate(classement)])
    await ctx.send("🏆 **Leaderboard** 🏆\n" + text)

@bot.command()
async def meme(ctx):
    resp = requests.get("https://meme-api.com/gimme/ProgrammerHumor")
    if resp.status_code == 200:
        data = resp.json()
        await ctx.send(data["url"])
    else:
        await ctx.send("😢 Impossible de récupérer un meme.")

@bot.command()
async def coffee(ctx):
    await ctx.send(f"☕ {ctx.author.mention} propose une pause café ! Réagissez avec ☕ si vous êtes partants !")

bot.run(TOKEN)
