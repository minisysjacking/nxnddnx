import discord
from discord import app_commands
from discord.ext import commands
import subprocess
import os

# -----------------------------
# TOKEN (from environment variable)
# -----------------------------
TOKEN = os.getenv("MTQ3NTYxODA4MDExNjcwNzYwOQ.Gur17R.jd3vD411ZV-Lex6EowdivOkSpBOv7PR7_81l_A")
if not TOKEN:
    raise ValueError("Bot token not found. Set TOKEN in Railway environment variables.")

# -----------------------------
# INTENTS & BOT SETUP
# -----------------------------
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# -----------------------------
# TOOL EXECUTION FUNCTION
# -----------------------------
async def run_tool(tool_name, target):
    if tool_name == "sherlock":
        process = subprocess.run(
            ["python3", "-m", "sherlock", target, "--print-found"],
            capture_output=True,
            text=True
        )
        return process.stdout[:1900]

    elif tool_name == "whois":
        process = subprocess.run(
            ["whois", target],
            capture_output=True,
            text=True
        )
        return process.stdout[:1900]

    elif tool_name == "nslookup":
        process = subprocess.run(
            ["nslookup", target],
            capture_output=True,
            text=True
        )
        return process.stdout[:1900]

    return "Tool not configured."

# -----------------------------
# DROPDOWN MENU
# -----------------------------
class ToolSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Sherlock", description="Username OSINT"),
            discord.SelectOption(label="WHOIS", description="Domain lookup"),
            discord.SelectOption(label="NSLookup", description="DNS lookup"),
        ]
        super().__init__(placeholder="Select an OSINT tool...", options=options)

    async def callback(self, interaction: discord.Interaction):
        tool_map = {
            "Sherlock": "sherlock",
            "WHOIS": "whois",
            "NSLookup": "nslookup"
        }
        selected_tool = tool_map[self.values[0]]
        await interaction.response.send_modal(TargetModal(selected_tool))

# -----------------------------
# MODAL INPUT
# -----------------------------
class TargetModal(discord.ui.Modal, title="Enter Target"):
    target = discord.ui.TextInput(label="Target (username/domain/IP)")

    def __init__(self, tool_name):
        super().__init__()
        self.tool_name = tool_name

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer()
        result = await run_tool(self.tool_name, self.target.value)
        if not result.strip():
            result = "No results found."
        await interaction.followup.send(f"```\n{result}\n```")

# -----------------------------
# VIEW (Dropdown container)
# -----------------------------
class HelpView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ToolSelect())

# -----------------------------
# SLASH COMMAND
# -----------------------------
@bot.tree.command(name="sudo", description="Security toolkit")
@app_commands.describe(action="Type help")
async def sudo(interaction: discord.Interaction, action: str):
    if action.lower() == "help":
        embed = discord.Embed(
            title="Spy0 Security Toolkit",
            description="Select a tool from the dropdown menu.",
            color=0x2f3136
        )
        await interaction.response.send_message(embed=embed, view=HelpView(), ephemeral=True)
    else:
        await interaction.response.send_message("Unknown action.", ephemeral=True)

# -----------------------------
# SYNC COMMANDS ON READY
# -----------------------------
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")

# -----------------------------
# RUN BOT
# -----------------------------
bot.run(TOKEN)
