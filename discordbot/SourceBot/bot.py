import discord
from discord.ext import commands
from discord import app_commands
import os
import asyncio
from datetime import datetime

# Конфигурация
BOT_TOKEN = "MTQ2NzA5NjExMTkzNTI2Mjc3MA.Gg-lrX.qNsqnw6c_UXXdLgxFivQ_snq2Cv12U3f6MeF3s"
ADMIN_ROLE_ID = 1467107365529849912
TICKET_CATEGORY_ID = 1470760912955900098
LOGS_CHANNEL_ID = None  # Установите ID канала для логов

# Путь к логотипу
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GHOST_PATH = os.path.join(SCRIPT_DIR, "assets", "ghost.png")

# Цены
PRICES = {
    "1d": {"name": "1 день", "price": "190₽ (~$2.5)", "prefix": "1d"},
    "7d": {"name": "7 дней", "price": "490₽ (~$6.5)", "prefix": "7d"},
    "30d": {"name": "30 дней", "price": "1190₽ (~$16)", "prefix": "30d"},
    "LT": {"name": "Навсегда", "price": "3790₽ (~$50)", "prefix": "LT"}
}

# Настройка бота
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


async def send_ticket_log(guild: discord.Guild, action: str, user: discord.User, 
                          channel: discord.TextChannel, plan: dict = None, 
                          closed_by: discord.User = None, color: discord.Color = None):
    """Отправка лога о действии с тикетом"""
    if not LOGS_CHANNEL_ID:
        return
    
    logs_channel = guild.get_channel(LOGS_CHANNEL_ID)
    if not logs_channel:
        return
    
    now = datetime.now()
    timestamp = int(now.timestamp())
    
    if action == "открыт":
        embed = discord.Embed(
            title="🎫 Тикет открыт",
            color=color or discord.Color.green(),
            timestamp=now
        )
        embed.add_field(name="👤 Пользователь", value=f"{user.mention}\n`{user.name}` (ID: {user.id})", inline=True)
        embed.add_field(name="📁 Канал", value=f"{channel.mention}\n`{channel.name}`", inline=True)
        if plan:
            embed.add_field(name="📦 Тариф", value=f"**{plan['name']}**\n{plan['price']}", inline=True)
        embed.add_field(name="🕐 Время", value=f"<t:{timestamp}:F>\n<t:{timestamp}:R>", inline=False)
        
    elif action == "закрыт":
        embed = discord.Embed(
            title="🔒 Тикет закрыт",
            color=color or discord.Color.red(),
            timestamp=now
        )
        embed.add_field(name="📁 Канал", value=f"`{channel.name}`", inline=True)
        embed.add_field(name="👮 Закрыл", value=f"{closed_by.mention}\n`{closed_by.name}`", inline=True)
        embed.add_field(name="🕐 Время", value=f"<t:{timestamp}:F>\n<t:{timestamp}:R>", inline=False)
    
    embed.set_footer(text="Source Cheat • Ticket Logs")
    
    try:
        await logs_channel.send(embed=embed)
    except Exception as e:
        print(f"Ошибка отправки лога: {e}")


# Выпадающее меню выбора подписки
class SubscriptionDropdown(discord.ui.Select):
    def __init__(self):
        # Кастомный эмодзи для всех опций
        custom_emoji = discord.PartialEmoji(name="ghost", id=1470766344004960359)
        
        options = [
            discord.SelectOption(
                label="1 день — 190₽",
                description="Все функции на 1 день",
                emoji=custom_emoji,
                value="1d"
            ),
            discord.SelectOption(
                label="7 дней — 490₽",
                description="Все функции на 7 дней",
                emoji=custom_emoji,
                value="7d"
            ),
            discord.SelectOption(
                label="30 дней — 1190₽",
                description="Все функции + приоритетная поддержка",
                emoji=custom_emoji,
                value="30d"
            ),
            discord.SelectOption(
                label="Навсегда — 3790₽",
                description="Пожизненный доступ + приоритетная поддержка",
                emoji=custom_emoji,
                value="LT"
            ),
        ]
        super().__init__(
            placeholder="🛒 Выберите срок подписки...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="subscription_select"
        )

    async def callback(self, interaction: discord.Interaction):
        plan = self.values[0]
        await create_ticket(interaction, plan)


class SubscriptionSelectView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SubscriptionDropdown())


class BuyButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label="🛒 Купить", style=discord.ButtonStyle.green, custom_id="buy_button")
    async def buy_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="🛒 Выберите подписку",
            description="Выберите срок подписки на **Source Cheat**\n\n"
                        "**1 день** — 190₽ (~$2.5)\n"
                        "**7 дней** — 490₽ (~$6.5)\n"
                        "**30 дней** — 1190₽ (~$16)\n"
                        "**Навсегда** — 3790₽ (~$50)\n\n"
                        "<:website:1470767504166093012> [Сайт](https://sourcecheat.net/)  |  <:telegram:1470766363592097885> [Telegram](https://t.me/sourcecheat)",
            color=discord.Color.from_rgb(83, 95, 212)
        )
        embed.set_footer(text="Source Cheat • Лучший external чит для Alt:V")
        
        view = SubscriptionSelectView()
        
        try:
            if os.path.exists(GHOST_PATH):
                file = discord.File(GHOST_PATH, filename="ghost.png")
                embed.set_thumbnail(url="attachment://ghost.png")
                await interaction.response.send_message(embed=embed, view=view, file=file, ephemeral=True)
            else:
                await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        except Exception as e:
            print(f"Ошибка в buy_button: {e}")
            await interaction.response.send_message("❌ Произошла ошибка. Попробуйте позже.", ephemeral=True)


async def create_ticket(interaction: discord.Interaction, plan: str):
    """Создание тикета"""
    # Сразу отвечаем Discord, что обрабатываем запрос
    await interaction.response.defer(ephemeral=True)
    
    try:
        guild = interaction.guild
        user = interaction.user
        
        plan_info = PRICES[plan]
        ticket_name = f"{plan_info['prefix']}-{user.name}"
        
        # Проверяем существующие тикеты
        for channel in guild.text_channels:
            if channel.name.lower().endswith(f"-{user.name.lower()}"):
                await interaction.followup.send(
                    "❌ У вас уже есть открытый тикет!", 
                    ephemeral=True
                )
                return
        
        # Права доступа
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True, manage_channels=True)
        }
        
        admin_role = guild.get_role(ADMIN_ROLE_ID)
        if admin_role:
            overwrites[admin_role] = discord.PermissionOverwrite(
                read_messages=True, 
                send_messages=True, 
                manage_channels=True
            )
        
        # Получаем категорию
        category = guild.get_channel(TICKET_CATEGORY_ID)
        
        # Создаем канал
        ticket_channel = await guild.create_text_channel(
            name=ticket_name,
            category=category,
            overwrites=overwrites
        )
        
        # Embed для тикета
        ticket_embed = discord.Embed(
            title="🎫 Новый заказ",
            description=f"**Пользователь:** {user.mention}\n"
                       f"**План:** {plan_info['name']}\n"
                       f"**Цена:** {plan_info['price']}\n\n"
                       f"Администратор скоро свяжется с вами!",
            color=discord.Color.green()
        )
        ticket_embed.set_footer(text="Source Cheat • https://sourcecheat.net/")
        
        close_view = CloseTicketView()
        mention_text = f"{user.mention}"
        if admin_role:
            mention_text += f" | {admin_role.mention}"
        
        await ticket_channel.send(content=mention_text, embed=ticket_embed, view=close_view)
        
        # Отправляем лог о создании тикета
        await send_ticket_log(
            guild=guild,
            action="открыт",
            user=user,
            channel=ticket_channel,
            plan=plan_info,
            color=discord.Color.green()
        )
        
        await interaction.followup.send(
            f"✅ Тикет создан: {ticket_channel.mention}",
            ephemeral=True
        )
        
    except discord.Forbidden:
        await interaction.followup.send(
            "❌ У бота недостаточно прав для создания канала!\nДайте боту права: Manage Channels",
            ephemeral=True
        )
    except Exception as e:
        print(f"Ошибка создания тикета: {e}")
        await interaction.followup.send(
            f"❌ Ошибка: {str(e)}",
            ephemeral=True
        )


class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label="🔒 Закрыть тикет", style=discord.ButtonStyle.danger, custom_id="close_ticket")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        admin_role = interaction.guild.get_role(ADMIN_ROLE_ID)
        is_admin = admin_role in interaction.user.roles if admin_role else interaction.user.guild_permissions.administrator
        
        if not is_admin:
            await interaction.response.send_message(
                "❌ Только администраторы могут закрывать тикеты!",
                ephemeral=True
            )
            return
        
        await interaction.response.send_message("🔒 Тикет будет закрыт через 5 секунд...")
        
        # Отправляем лог о закрытии тикета
        await send_ticket_log(
            guild=interaction.guild,
            action="закрыт",
            user=interaction.user,
            channel=interaction.channel,
            closed_by=interaction.user,
            color=discord.Color.red()
        )
        
        await asyncio.sleep(5)
        await interaction.channel.delete()


@bot.event
async def on_ready():
    print(f"✅ Бот {bot.user.name} запущен!")
    print(f"ID: {bot.user.id}")
    print(f"Логотип: {'✅ Найден' if os.path.exists(GHOST_PATH) else '❌ Не найден'} ({GHOST_PATH})")
    print("------")
    
    # Регистрируем persistent views
    bot.add_view(BuyButton())
    bot.add_view(CloseTicketView())
    bot.add_view(SubscriptionSelectView())
    
    # Синхронизируем слэш-команды (мгновенно для каждого сервера)
    try:
        for guild in bot.guilds:
            bot.tree.copy_global_to(guild=guild)
            synced = await bot.tree.sync(guild=guild)
            print(f"✅ Синхронизировано {len(synced)} команд для {guild.name}: {[cmd.name for cmd in synced]}")
    except Exception as e:
        print(f"❌ Ошибка синхронизации: {e}")


@bot.tree.command(name="shop", description="Открыть магазин Source Cheat")
@app_commands.checks.has_permissions(administrator=True)
async def shop(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Source Cheat",
        description="**Лучший external чит для Alt:V**\n\n"
                    "✨ **Возможности:**\n"
                    "• Aimbot (Mouse aim & Silent aim)\n"
                    "• ESP\n"
                    "• Streamproof\n"
                    "• Облачные конфиги\n"
                    "• Регулярные обновления\n\n"
                    "<:website:1470767504166093012> [Сайт](https://sourcecheat.net/)  |  <:telegram:1470766363592097885> [Telegram](https://t.me/sourcecheat)",
        color=discord.Color.from_rgb(83, 95, 212)
    )
    
    view = BuyButton()
    
    try:
        if os.path.exists(GHOST_PATH):
            file = discord.File(GHOST_PATH, filename="ghost.png")
            embed.set_thumbnail(url="attachment://ghost.png")
            await interaction.response.send_message(embed=embed, view=view, file=file)
        else:
            await interaction.response.send_message(embed=embed, view=view)
    except Exception as e:
        print(f"Ошибка /shop: {e}")
        await interaction.response.send_message(embed=embed, view=view)


@bot.tree.command(name="setup", description="Настроить сообщение магазина (только для админов)")
@app_commands.checks.has_permissions(administrator=True)
async def setup(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Source Cheat",
        description="**Лучший external чит для Alt:V**\n\n"

                    "💰 **Цены:**\n"
                    "• 1 день — 190₽ (~$2.5)\n"
                    "• 7 дней — 490₽ (~$6.5)\n"
                    "• 30 дней — 1190₽ (~$16)\n"
                    "• Навсегда — 3790₽ (~$50)\n\n"
                    "<:website:1470767504166093012> [Сайт](https://sourcecheat.net/)  |  <:telegram:1470766363592097885> [Telegram](https://t.me/sourcecheat)",
        color=discord.Color.from_rgb(83, 95, 212)
    )
    
    view = BuyButton()
    
    # Сначала отвечаем на interaction
    await interaction.response.send_message("✅ Сообщение магазина создано!", ephemeral=True)
    
    # Потом отправляем сообщение в канал
    try:
        if os.path.exists(GHOST_PATH):
            file = discord.File(GHOST_PATH, filename="ghost.png")
            embed.set_thumbnail(url="attachment://ghost.png")
            await interaction.channel.send(embed=embed, view=view, file=file)
        else:
            await interaction.channel.send(embed=embed, view=view)
    except Exception as e:
        print(f"Ошибка /setup: {e}")


@bot.tree.command(name="setlogs", description="Установить канал для логов тикетов")
@app_commands.checks.has_permissions(administrator=True)
async def setlogs(interaction: discord.Interaction, channel: discord.TextChannel):
    global LOGS_CHANNEL_ID
    LOGS_CHANNEL_ID = channel.id
    
    embed = discord.Embed(
        title="✅ Канал логов установлен",
        description=f"Все логи тикетов будут отправляться в {channel.mention}",
        color=discord.Color.green()
    )
    embed.add_field(name="📋 Логируемые события", value="• Открытие тикета\n• Закрытие тикета", inline=False)
    embed.set_footer(text="Source Cheat • Ticket System")
    
    await interaction.response.send_message(embed=embed, ephemeral=True)
    
    # Отправляем тестовое сообщение в канал логов
    test_embed = discord.Embed(
        title="🔧 Система логов активирована",
        description="Этот канал теперь получает логи тикетов.",
        color=discord.Color.blue()
    )
    test_embed.set_footer(text=f"Настроено: {interaction.user.name}")
    await channel.send(embed=test_embed)


if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    
    # Обработчик ошибок команд
    @bot.tree.error
    async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message(
                "❌ У вас нет прав для использования этой команды!",
                ephemeral=True
            )
        else:
            print(f"Ошибка команды: {error}")
            if not interaction.response.is_done():
                await interaction.response.send_message(
                    "❌ Произошла ошибка при выполнении команды.",
                    ephemeral=True
                )
    
    print("Запуск бота...")
    print(f"Логотип существует: {os.path.exists(GHOST_PATH)}")
    
    try:
        bot.run(BOT_TOKEN)
    except discord.LoginFailure:
        print("❌ Неверный токен! Перейдите в Discord Developer Portal и сбросьте токен.")
        input("Нажмите Enter для выхода...")
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")
        input("Нажмите Enter для выхода...")
