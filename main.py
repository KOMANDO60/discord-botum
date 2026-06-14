import discord
from discord.ext import commands
from discord import app_commands
import random

# Botun niyetlerini (Intents) tanımlıyoruz
intents = discord.Intents.default()
intents.message_content = True  # Küfür/Reklam koruması için şarttır
intents.members = True          # Üye yönetim izni

class MyBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # Yazdığımız slash (/) komutlarını Discord'a kaydeder
        await self.tree.sync()
        print("🚀 Slash komutları başarıyla senkronize edildi!")

bot = MyBot()

@bot.event
async def on_ready():
    print(f"✅ {bot.user} olarak giriş yapıldı ve bot aktif!")
    # Botun Discord'daki durumunu (Aktivitesini) ayarlama
    await bot.change_presence(activity=discord.Game(name="/yardım | Gelişmiş Sistemler"))


# ====================================================================
# 🛡️ 1. SİSTEM: KORUMA & MODERASYON (Küfür Filtresi ve Ban Komutu)
# ====================================================================

# Sunucuda engellemek istediğin kelimeleri/linkleri buraya ekleyebilirsin
YASAKLI_KELIMELER = ["küfür1", "reklamlinki.com", "hakaret1"] 

@bot.event
async def on_message(message):
    if message.author.bot:  # Bot kendi mesajlarını kontrol etmesin
        return

    # Mesajı küçülterek kontrol ediyoruz
    if any(kelime in message.content.lower() for kelime in YASAKLI_KELIMELER):
        await message.delete()  # Yasaklı mesajı sunucudan siler
        await message.channel.send(f"⚠️ {message.author.mention}, bu sunucuda yasaklı kelime/reklam kullanımı yasaktır!", delete_after=5)
        return

    # Diğer normal komutların çalışmaya devam etmesi için bu şarttır
    await bot.process_commands(message)

# Kullanıcı Yasaklama (Ban) Komutu
@bot.tree.command(name="ban", description="Huzuru bozan bir kullanıcıyı sunucudan yasaklar.")
@app_commands.checks.has_permissions(ban_members=True)
@app_commands.describe(uye="Yasaklanacak üye", sebep="Yasaklanma nedeni")
async def ban(interaction: discord.Interaction, uye: discord.Member, sebep: str = "Belirtilmedi"):
    await uye.ban(reason=sebep)
    await interaction.response.send_message(f"🚫 {uye.mention} sunucudan yasaklandı.\n**Sebep:** {sebep}")

# Yetkisi olmayan biri ban komutunu kullanmaya çalışırsa:
@ban.error
async def ban_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("❌ Bu komutu kullanmak için `Üyeleri Yasakla` yetkisine sahip olmalısın!", ephemeral=True)


# ====================================================================
# 💡 2. SİSTEM: İSTEK & ÖNERİ SİSTEMİ
# ====================================================================

@bot.tree.command(name="öneri", description="Sunucu için bir istek veya öneride bulunun.")
@app_commands.describe(mesaj="Öneriniz nedir?")
async def oneri(interaction: discord.Interaction, mesaj: str):
    # ⚠️ ÖNEMLİ: Aşağıdaki rakamların yerine önerilerin düşmesini istediğin kanalın ID'sini yazmalısın!
    LOG_KANAL_ID = 1498706936667832480
    kanal = interaction.guild.get_channel(LOG_KANAL_ID)
    
    if kanal is None:
        await interaction.response.send_message("❌ Öneri kanalı ayarlanmamış veya bulunamadı. Lütfen yetkililere bildirin.", ephemeral=True)
        return

    # Şık bir kutu (Embed) mesajı oluşturuyoruz
    embed = discord.Embed(title="💡 Yeni Bir Öneri Geldi!", description=mesaj, color=discord.Color.blurple())
    embed.set_footer(text=f"Öneriyi Gönderen: {interaction.user.name}", icon_url=interaction.user.avatar.url if interaction.user.avatar else None)
    
    # Kanalda mesajı paylaş ve oylama için otomatik tepki ekle
    msg = await kanal.send(embed=embed)
    await msg.add_reaction("👍")
    await msg.add_reaction("👎")
    
    await interaction.response.send_message("✅ Öneriniz başarıyla yetkililere iletildi, teşekkür ederiz!", ephemeral=True)


# ====================================================================
# 🎮 3. SİSTEM: EĞLENCE SİSTEMİ
# ====================================================================

# Yazı Tura Komutu
@bot.tree.command(name="yazıtura", description="Yazı mı tura mı? Şansını dene!")
async def yazitura(interaction: discord.Interaction):
    sonuc = random.choice(["🪙 Yazı!", "🪙 Tura!"])
    await interaction.response.send_message(f"Parayı havaya attım... Sonuç: **{sonuc}**")

# Sihirli 8-Ball Komutu
@bot.tree.command(name="8ball", description="Sorduğunuz soruya bot sihirli cevaplar verir.")
@app_commands.describe(soru="Sorunuz?")
async def eightball(interaction: discord.Interaction, soru: str):
    cevaplar = [
        "Kesinlikle evet!", "Buna güvenebilirsin.", "Kuşkusuz.", "Gördüğüm kadarıyla evet.",
        "Şimdi söylemesem daha iyi.", "Konsantre ol ve tekrar sor.", "Sonra tekrar sor.",
        "İçgüdülerim hayır diyor.", "Pek sanmıyorum.", "Dünyadaki hiçbir güç buna evet dedirtemez."
    ]
    secilen_cevap = random.choice(cevaplar)
    await interaction.response.send_message(f"🔮 **Soru:** {soru}\n🧠 **Cevap:** {secilen_cevap}")


# ====================================================================
# ⚙️ BOTU ÇALIŞTIRMA (TOKEN)
# ====================================================================
bot.run('MTIyNTUwMDE2MDE4OTAwNTk3Ng.GAy1oj.GiNyL0en1PhumfpyF6BYzFLyaUVjFzu2uEYJ6s')