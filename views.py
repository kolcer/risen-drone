import time
import random

from globals import *
from database import *
from rated import *
from roles import *
from globals import *

class ShowProfile(discord.ui.View):
    def __init__(self, *, timeout=180):
        super().__init__(timeout=timeout)
        self.cp = 0
        self.data = ["", "", "", "", "", "", "", ""]
        self.footers = ["", "", "", "", "", "", "", ""]

        self.titles = [
            "{user}'s total climbs",
            "{user}'s best times in Basic Tower",
            "{user}'s best times in Classic Tower",
            "{user}'s best times in Pro Tower",
            "{user}'s best times in Infinite Tower",
            "{user}'s secret roles",
            "{user}'s locked roles",
            "{user}'s stats",
        ]

        self.sidecolor = [
            "cf600c",
            "19c448",
            "19c448",
            "688bd4",
            "a449be",
            "FFA500",   
            "FF0000",
            "FFC0CB",
        ]  

        self.embed = None
    
    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        try:
            if self.message:
                await self.message.edit(embed=self.embed, view=self)
        except discord.NotFound:
            pass
        except discord.HTTPException as e:
            await DRONEPRINT(f"Failed to edit message on timeout: {e}")

    async def send(self, ch):
        self.message = await ch.send(view=self)
        await self.update_message()

    def create_embed(self):
        embed = discord.Embed()
        embed.title = self.titles[self.cp].format(user=self.target.display_name)
        embed.description = self.data[self.cp]
        embed.set_footer(text=self.footers[self.cp].format(usr=self.target.display_name, stotal=self.counter["AllSecret"], ltotal=self.counter["AllLocked"], scurrent=self.counter["Secret"], lcurrent=self.counter["Locked"]))

        if self.counter["Secret"] != self.counter["AllSecret"]:
            embed.color = discord.Colour(int(self.sidecolor[self.cp], 16)) 
        else:
            embed.color = discord.Colour(int("FFD700", 16)) 

        self.embed = embed
        return embed

    async def update_message(self):
        self.update_buttons()
        await self.message.edit(embed=self.create_embed(), view=self)

    def update_buttons(self):
        if self.cp == 0:
            self.first_page_button.disabled = True
            self.prev_button.disabled = True
            self.first_page_button.style = discord.ButtonStyle.gray
            self.prev_button.style = discord.ButtonStyle.gray
        else:
            self.first_page_button.disabled = False
            self.prev_button.disabled = False
            self.first_page_button.style = discord.ButtonStyle.green
            self.prev_button.style = discord.ButtonStyle.primary

        if self.cp == 7:
            self.next_button.disabled = True
            self.last_page_button.disabled = True
            self.last_page_button.style = discord.ButtonStyle.gray
            self.next_button.style = discord.ButtonStyle.gray
        else:
            self.next_button.disabled = False
            self.last_page_button.disabled = False
            self.last_page_button.style = discord.ButtonStyle.green
            self.next_button.style = discord.ButtonStyle.primary

    async def check_requester(self, interaction):
            if interaction.user != self.requester:
                await INTERACTION(interaction, "Keep your hands to yourself.", True)
                return

    @discord.ui.button(label="|<", style=discord.ButtonStyle.green)
    async def first_page_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await self.check_requester(interaction)
        await DEFER(interaction)
        self.cp = 0

        await self.update_message()

    @discord.ui.button(label="<", style=discord.ButtonStyle.primary)
    async def prev_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await self.check_requester(interaction)
        await DEFER(interaction)
        self.cp -= 1
        await self.update_message()

    @discord.ui.button(label=">", style=discord.ButtonStyle.primary)
    async def next_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await self.check_requester(interaction)
        await DEFER(interaction)
        self.cp += 1
        await self.update_message()

    @discord.ui.button(label=">|", style=discord.ButtonStyle.green)
    async def last_page_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await self.check_requester(interaction)
        await DEFER(interaction)
        self.cp = 7
        await self.update_message()

class ShowEggs(discord.ui.View):
    def __init__(self, *, timeout=180):
        super().__init__(timeout=timeout)
        self.message = None
        self.cp = 0  # Current page index
        self.sidecolor = "FFA500"
        self.embed = None
        self.target = None
        self.requester = None

        self.counter = {
            "Eggs": 0,
            "AllEggs": 0,
        }

        self.title = "{user}'s basket"

        # Dynamic lists initialized empty
        self.data = []
        self.footers = []

    @property
    def max_page(self) -> int:
        total_pages = len(self.data)
        if total_pages == 0:
            return 0

        is_admin = EXTRA_ROLES["admin"] in self.requester.roles
        # Non-admins cap at index 1 (Page 2), admins can view all pages
        return total_pages - 1 if is_admin else min(1, total_pages - 1)

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True
        if self.message:
            await self.message.edit(embed=self.embed, view=self)

    async def send(self, ch):
        self.message = await ch.send(view=self)
        await self.update_message()

    def create_embed(self):
        embed = discord.Embed()
        embed.title = self.title.format(user=self.target.display_name)
        embed.description = (
            self.data[self.cp] if self.cp < len(self.data) else ""
        )

        footer_text = (
            self.footers[self.cp] if self.cp < len(self.footers) else ""
        )
        embed.set_footer(
            text=footer_text.format(
                usr=self.target.display_name,
                etotal=self.counter["AllEggs"],
                ecurrent=self.counter["Eggs"],
            )
        )

        embed.color = discord.Colour(int(self.sidecolor, 16))
        self.embed = embed
        return embed

    async def update_message(self):
        self.update_buttons()
        await self.message.edit(embed=self.create_embed(), view=self)

    def update_buttons(self):
        # Disable prev button at start
        if self.cp <= 0:
            self.prev_button.disabled = True
            self.prev_button.style = discord.ButtonStyle.gray
        else:
            self.prev_button.disabled = False
            self.prev_button.style = discord.ButtonStyle.primary

        # Disable next button at maximum allowed page
        if self.cp >= self.max_page:
            self.next_button.disabled = True
            self.next_button.style = discord.ButtonStyle.gray
        else:
            self.next_button.disabled = False
            self.next_button.style = discord.ButtonStyle.primary

    async def check_requester(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.requester:
            await INTERACTION(
                interaction, "You wish these eggs were yours.", True
            )
            return False
        return True

    @discord.ui.button(label="<", style=discord.ButtonStyle.primary)
    async def prev_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        if not await self.check_requester(interaction):
            return
        await DEFER(interaction)
        self.cp = max(0, self.cp - 1)
        await self.update_message()

    @discord.ui.button(label=">", style=discord.ButtonStyle.primary)
    async def next_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        if not await self.check_requester(interaction):
            return
        await DEFER(interaction)
        self.cp = min(self.max_page, self.cp + 1)
        await self.update_message()

class ShowCommands(discord.ui.View):    
    data = [
        '''
        Please use these commands only in <#750060041289072771>

**/morph** *[alignment]*
➡️ Get chosen alignment role in this server (Remember to always read the server rules)

**/demorph** *[alignment]*
➡️ Remove chosen alignment role

**/sub** *[ping role]*
➡️ Subscribe to chosen ping role

**/unsub** *[ping role]*
➡️ Unsubscribe from chosen ping role

**/tip** *[alignment]*
➡️ Show chosen alignment tip

**/trivia** *[alignment]*
➡️ Show chosen alignment trivia
        ''',

        '''
        Again, use these commands in <#750060041289072771>!

**/link**
➡️ Link your Roblox account data with me, and I will display them in...

**/show profile**
➡️ ...this command. Shows Total Climbs and Best Climbs for each alignment as well as secret roles.

**happy birthday broken drone** (bd for short)
➡️ You should not forget this

**/cast** *[alignment]*
➡️ Your favorite Alignment's rig, but on Discord

**drone of wisdom**
➡️ Receive wisdom directly from myself that will change how you perceive the world

**bd tell me, [question]**
➡️ I know all, ask me

**/poll**
➡️ Create a poll with a question and its possible answers, votes will be revealed when it's closed 

**/reset**
➡️ Use this command if I become unresponsive (which I won't) (3 users required)



** USER COMMANDS **

**/scold** *[username]*
➡️ They should not have done that

**/praise** *[username]*
➡️ They did well
        ''',

        '''
        I hope you did not forget, but use these commands in <#750060041289072771>

**/play lucid ladders**
➡️ Start Lucid Ladders minigame (requires at least 2 players)

**/play quiz**
➡️ Start Crazy Stairs knowledge quiz (2 players required, 20 questions, timed)

**/hangman**
➡️ Play hangman with the other members or by yourself

**/play tic tac toe**
➡️ Start a Tic Tac Toe match
        ''',

        '''
        I hope you showed these commands in <#813882658156838923> 

**|ispy** *[channel-name]*
➡️ Start an "ispy" mini-game in the specified channel

**|quiz** *[action] [?]*
➡️ New: Creates a new quiz question with the format "Question|Correct answer|Option 1|Option 2|Option 3|[Automatic user mention +] Good response|Bad response".
Count: Displays the number of currently existing quiz questions.
Print: Prints a specified quiz question with its answer, options, and responses. Specify the question index in the [?] section.
List: Lists all current quiz questions.
Delete: Deletes the specified quiz question by index.

**|makesay** *[channel-name] [message]*
➡️ Have the bot repeat what you say

**|ckr to/from** *[username]*
➡️ Give/remove the Chat Killer role

**|nr** *[name]*
➡️ Create new custom role :bangbang:

**|un/assign** *[!!USER ID!!] [role-name]*
➡️ Remove/assign custom roles :bangbang:

**|purge role** *[role-name]*
➡️ Delete a custom role :bangbang:

**|buttons** *[num] [channel]*
➡️ Start button minigame
1: Fake Interaction
2: So Many Buttons
3: Help Broken Drone
4: Poll
100: Architect Egg
101: Sleazy Egg


:bangbang: Must be in the FUN_ROLES list in globals.py
        ''',
    ] 

    cp  = 0
    titles = [
        "Basic Commands",
        "Fun Commands",
        "Minigames Commands",
        "Drone Master Commands"
    ]

    footers = [
        "Morph to your favorite Alignments and subscribe to various pings to be notified of stuff.", 
        "Use my commands and have some fun. !!Discriminator no longer has to be included for the command to work!!", 
        "Play some of the minigames currently available. They require participation from more people.",
        "What are you up to??"
    ]
    
    sidecolor = [
        "FFA500",
        "FF0000",
        "FFC0CB",
        "FFC0CB"
    ]

    data_original = data.copy()
    footers_original = footers.copy()
    titles_original = titles.copy()
    
    embed = None
    
    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        await self.message.edit(embed=self.embed, view=self)

    async def send(self, ch):
        self.message = await ch.send(view=self)
        await self.update_message()

    def create_embed(self):
        embed = discord.Embed()
        embed.title = self.titles[self.cp]
        embed.description = self.data[self.cp]
        embed.set_footer(text=self.footers[self.cp])

        embed.color = discord.Colour(int(self.sidecolor[self.cp], 16)) 
        self.embed = embed
        return embed

    async def update_message(self):
        self.update_buttons()
        await self.message.edit(embed=self.create_embed(), view=self)

    def update_buttons(self):
        if self.cp == 0:
            self.first_page_button.disabled = True
            self.prev_button.disabled = True
            self.first_page_button.style = discord.ButtonStyle.gray
            self.prev_button.style = discord.ButtonStyle.gray
        else:
            self.first_page_button.disabled = False
            self.prev_button.disabled = False
            self.first_page_button.style = discord.ButtonStyle.green
            self.prev_button.style = discord.ButtonStyle.primary

        if self.cp == 2 or self.cp == 3:
            self.next_button.disabled = True
            self.last_page_button.disabled = True
            self.last_page_button.style = discord.ButtonStyle.gray
            self.next_button.style = discord.ButtonStyle.gray
        else:
            self.next_button.disabled = False
            self.last_page_button.disabled = False
            self.last_page_button.style = discord.ButtonStyle.green
            self.next_button.style = discord.ButtonStyle.primary

        if self.cp == 3:
            self.admin_button.disabled = True
            self.admin_button.style = discord.ButtonStyle.gray
        else:
            self.admin_button.disabled = False
            self.admin_button.style = discord.ButtonStyle.red

        if not EXTRA_ROLES['admin'] in self.requester.roles:
            self.admin_button.disabled = True


    async def check_requester(self, interaction, button):
            if interaction.user != self.requester:
                await INTERACTION(interaction, "You did not ask for help, did you?", True)
                return
            
            if button.custom_id == 'admin':
                if not EXTRA_ROLES['admin'] in interaction.user.roles:
                    await INTERACTION(interaction, "You somehow clicked the button, however, its content is far from your reach.", True)
                    return
                
    async def check_channel(self):
            if self.channel.id != 813882658156838923:
                self.data[3] = "🛡️"
                self.titles[3] = "Shield Simulator"
                self.footers[3] = "Shiny!"
            else:
                self.data[3] = self.data_original[3]
                self.titles[3] = self.titles_original[3]
                self.footers[3] = self.footers_original[3]
            

    @discord.ui.button(label="|<", custom_id='0', style=discord.ButtonStyle.green)
    async def first_page_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await self.check_requester(interaction, button)
        await DEFER(interaction)
        self.cp = 0

        await self.update_message()

    @discord.ui.button(label="<", custom_id='1', style=discord.ButtonStyle.primary)
    async def prev_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await self.check_requester(interaction, button)
        await DEFER(interaction)
        self.cp -= 1
        await self.update_message()

    @discord.ui.button(label=">", custom_id='2', style=discord.ButtonStyle.primary)
    async def next_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await self.check_requester(interaction, button)
        await DEFER(interaction)
        self.cp += 1
        await self.update_message()

    @discord.ui.button(label=">|", custom_id='3', style=discord.ButtonStyle.green)
    async def last_page_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await self.check_requester(interaction, button)
        await DEFER(interaction)
        self.cp = 2
        await self.update_message()

    @discord.ui.button(label="🛡️", custom_id='admin', row=2, style=discord.ButtonStyle.red)
    async def admin_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await self.check_requester(interaction, button)
        await self.check_channel()
        await DEFER(interaction)
        self.cp = 3
        await self.update_message()

class SplicerView(discord.ui.View):
    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        disableSplicer()

        await EDIT_VIEW_MESSAGE(self.message, self.message.content, self)

    async def too_late(self):
        if self.toolate:
            await SEND(self.message.channel, "Too little, too late.")

        await self.on_timeout()

    @discord.ui.button(label="Refuse", custom_id = "SpliceNameNo", style = discord.ButtonStyle.red)
    async def declined(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        if usr == SPLICER_RIG["user"] and SPLICER_RIG["active"]:
            disableSplicer()
            
            await INTERACTION(interaction, "Splice request declined. That's too bad.", False)
            self.toolate = False
            self.stop()
        else:
            await INTERACTION(interaction, "Do not force your opinion on others.", True)

    @discord.ui.button(label="Accept your fate", custom_id = "SpliceNameYes", style = discord.ButtonStyle.green)
    async def accepted(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        if usr == SPLICER_RIG["user"] and SPLICER_RIG["active"]:
            await EDIT_NICK(usr, SPLICER_RIG["user-name"])
            await asyncio.sleep(1)
            await EDIT_NICK(RIG_DATA['rigCaster'], SPLICER_RIG['rigcaster-name'])

            disableSplicer()

            await INTERACTION(interaction, "Splice request accepted. Enjoy your new display names.", False)
            self.toolate = False
            self.stop()
        else:
            await INTERACTION(interaction, "Do not force your opinion on others.", True)

class ButtonGames_FakeInteractionFailed(discord.ui.View):

    FAKE_FAIL = [
        ["This interaction will not fail on my watch.", "Alright. That's enough clicking.", "I am being serious. If you keep going I'll get rate limited."],
        ["This interaction WILL fail on my watch.", "You got me.", "Yes, I was being funny."],
        ["You are not one to give up that easily.", "Persistent much?", "I heard that if you click the button enough times, Sleazel will give you a gift."],
        ["Still here?", "I'd figured you would just think this thing was broken and stop trying", "I was proved wrong."],
        ["Sleazel?!?", "Made you turn around.", "Made you think I made you turn around."],
        ["I am quite impressed, you found me out. Take this little secret role.", "I hope I did not make you feel that bad.", "Fun Fact: This button used to give a role."],
        ["Keep clicking for 100000 Robux.", "That click just now cost you 100000 Robux.", "Profit."],
        ["You know, I used to climb the stairs a while ago.", "It was pretty fun actually.", "But seeing people think they can stand on me is even more fun."],
        ["CON####GR###S##", "Y###U#####MA#######D######I####T#####J", "Do not worry. I am fine."],
        ["Once upon a time.", "There was a little drone that did not know what to do.", "But that was not me, because I am a genius."],
        ["Can you guess my favorite game?", "You have one more attempt.", "Why do you keep clicking the button? I asked a question."],
        ["This is the holy button.", "If you click it again you'll be cancelled.", "Blocked and reported."],
        ["Hmmm?", "Who goes there?!", "I was merely kidding, I see all."],
        ["There's a saying that goes like...", "If you click this button, you'll click the same button again.", "It seems they were right."],
        ["To be or not to be.", "That is the question.", "But I have an even more important question: Why are you still clicking this button?"],
        ["Are you 100% sure about this?", "This button is not for the faint of heart.", "You did not prove anything to me."],
    ]

    lineOfQuestioning = -1
    
    async def on_timeout(self):
        for item in self.children:
            item.label = "It's just a button."
            item.disabled = True

        await EDIT_VIEW_MESSAGE(self.message, "I was right.", self)

    async def too_late(self):
        if self.toolate:
            await SEND(BUTTONS["channel"], "Sleazel would have clicked it.")

        await self.on_timeout()

    @discord.ui.button(label="What's this?", style = discord.ButtonStyle.blurple)
    async def pressed(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        if usr not in self.users.keys():
            self.users[usr] = 0

            # Generate a random index within the bounds of the list size
            self.lineOfQuestioning = random.randint(0, len(self.FAKE_FAIL) - 1)
        else:
            self.users[usr] += 1

        if self.users[usr] == 0:
            self.users[usr] = self.users[usr]

        elif self.users[usr] == 1:
            self.users[usr] = self.users[usr]

        elif self.users[usr] == 2:
            await INTERACTION(interaction, self.FAKE_FAIL[self.lineOfQuestioning][0], True)

        elif self.users[usr] == 3:
            self.users[usr] = self.users[usr]

        elif self.users[usr] == 4:
            self.users[usr] = self.users[usr]

        elif self.users[usr] == 5:
            await INTERACTION(interaction, self.FAKE_FAIL[self.lineOfQuestioning][1], True)

        elif self.users[usr] == 6:
            await INTERACTION(interaction, self.FAKE_FAIL[self.lineOfQuestioning][2], True)

        elif self.users[usr] == 7:
            await INTERACTION(interaction, f"{usr.mention} has successfully clicked this button.", False)
            self.toolate = False

            # if not str(usr.id) in list_decoded_entries("Persistent Clicker"): 3 roles for 3 games are enough. next ones will not grant roles either.
            #     await add_entry_with_check("Persistent Clicker", usr)
            
            self.stop()

class ButtonGames_SoManyButtons(discord.ui.View):
    async def on_timeout(self):
        for item in self.children:
            item.label = "..."
            item.disabled = True

        await EDIT_VIEW_MESSAGE(self.message, "That's a wrap.", self)

    async def too_late(self):
        if self.toolate:
            await SEND(BUTTONS["channel"], "So many buttons to press, I was torn as well.")

        await self.on_timeout()

    async def process_click(self, interaction, button, usr):
        if button.custom_id == self.correct_button:
            await INTERACTION(interaction, f"{usr.mention} clicked the correct button.", False)
            button.style = discord.ButtonStyle.green
            self.toolate = False
            if not str(usr.id) in list_decoded_entries("Lucky Button"):
                await add_entry_with_check("Lucky Button", usr)
            self.stop()
        else:
            if self.pressed > len(BUTTONS["phase2labels"]) - 1:
                button.label = BUTTONS["phase2labels"][10]
                await EDIT_VIEW_MESSAGE(self.message, self.message.content, self)
            else:
                button.label = BUTTONS["phase2labels"][self.pressed]
            button.style = discord.ButtonStyle.red
            button.disabled = True


            self.pressed += 1
            await EDIT_VIEW_MESSAGE(self.message, self.message.content, self)
            await DEFER(interaction)

    @discord.ui.button(label="Button", custom_id = "1",  style = discord.ButtonStyle.blurple)
    async def B1(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "2",  style = discord.ButtonStyle.blurple)
    async def B2(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "3",  style = discord.ButtonStyle.blurple)
    async def B3(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "4",  style = discord.ButtonStyle.blurple)
    async def B4(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "5",  style = discord.ButtonStyle.blurple)
    async def B5(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "6",  style = discord.ButtonStyle.blurple)
    async def B6(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "7",  style = discord.ButtonStyle.blurple)
    async def B7(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "8",  style = discord.ButtonStyle.blurple)
    async def B8(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "9",  style = discord.ButtonStyle.blurple)
    async def B9(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "10",  style = discord.ButtonStyle.blurple)
    async def B10(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "11",  style = discord.ButtonStyle.blurple)
    async def B11(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "12",  style = discord.ButtonStyle.blurple)
    async def B12(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "13",  style = discord.ButtonStyle.blurple)
    async def B13(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "14",  style = discord.ButtonStyle.blurple)
    async def B14(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "15",  style = discord.ButtonStyle.blurple)
    async def B15(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "16",  style = discord.ButtonStyle.blurple)
    async def B16(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "17",  style = discord.ButtonStyle.blurple)
    async def B17(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "18",  style = discord.ButtonStyle.blurple)
    async def B18(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "19",  style = discord.ButtonStyle.blurple)
    async def B19(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "20",  style = discord.ButtonStyle.blurple)
    async def B20(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "21",  style = discord.ButtonStyle.blurple)
    async def B21(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "22",  style = discord.ButtonStyle.blurple)
    async def B22(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "23",  style = discord.ButtonStyle.blurple)
    async def B23(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "24",  style = discord.ButtonStyle.blurple)
    async def B24(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Button", custom_id = "25",  style = discord.ButtonStyle.blurple)
    async def B25(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

class ButtonGames_HelpBrokenDrone(discord.ui.View):
    async def on_timeout(self):
        for item in self.children:
            item.disabled = True
            if item.style != discord.ButtonStyle.green:
                item.style = discord.ButtonStyle.red
                item.label = "Empty"

        await EDIT_VIEW_MESSAGE(self.message, "Help is not needed anymore.", self)

    async def too_late(self):
        if self.toolate:
            await SEND(BUTTONS["channel"], "Where is the support when you need it?")
            await self.on_timeout()

    async def process_click(self, interaction, button, usr):
        if usr in self.users:
            await INTERACTION(interaction, "I need someone else now.", True)
            return
        elif str(usr.id) in self.roleowners:
            await INTERACTION(interaction, "You have been helpful to me in the past, but I don't require your assistance at the moment.", True)
            return

        self.users.append(usr)
        self.step += 1
        if self.step < 4:
            await DEFER(interaction)
            button.label = f"{usr.name}"
            button.style = discord.ButtonStyle.green
            button.disabled = True
            await EDIT_VIEW_MESSAGE(self.message, self.message.content, self)
        elif self.step == 4:
            self.toolate = False
            button.label = f"{usr.name}"
            button.style = discord.ButtonStyle.green
            button.disabled = True
            await self.on_timeout()
            await asyncio.sleep(10)
            newview = ButtonGames_HelpBrokenDroneFinal(timeout = 60)
            newview.users = self.users
            newview.clicked = []
            newview.message = self.message
            await EDIT_VIEW_MESSAGE(self.message, "Thank you, take this button for your efforts.", newview)

            await newview.wait()
            await newview.too_late()
            self.stop()

    @discord.ui.button(label="Broken Drone", custom_id = "1", style = discord.ButtonStyle.green, disabled = True)
    async def B1(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="2", custom_id = "2", style = discord.ButtonStyle.blurple)
    async def B2(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="3", custom_id = "3", style = discord.ButtonStyle.blurple)
    async def B3(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="4", custom_id = "4", style = discord.ButtonStyle.blurple)
    async def B4(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="5", custom_id = "5", style = discord.ButtonStyle.blurple)
    async def B5(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

class ButtonGames_HelpBrokenDroneFinal(discord.ui.View):
    async def on_closed(self):
        for item in self.children:
            item.disabled = True
            item.label = "Exhausted"

        await EDIT_VIEW_MESSAGE(self.message, "Good work.", self)

    async def too_late(self):
        if len(self.clicked) != len(self.users):
            await SEND(BUTTONS["channel"], "Someone didn't take my gift, but who cares.")

    @discord.ui.button(label="Take", style = discord.ButtonStyle.blurple)
    async def pressed(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        if usr not in self.users:
            await INTERACTION(interaction, "You did not help.", True)
            return
        elif usr in self.clicked:
            await INTERACTION(interaction, "I do not have any more buttons for you.", True)
            return
        
        self.clicked.append(usr)
        await INTERACTION(interaction, "Here, take this button.", True)
        await add_entry_with_check("Broken Drone Helper", usr)

        if len(self.clicked) == len(self.users):
            await self.on_closed()

class ButtonGames_ThrowingStuff(discord.ui.View):
    def __init__(self, *, timeout=180):
        super().__init__(timeout=timeout)
        self.embed = None
        self.users = []
        self.custom = True
        self.closed = False
        self.results = ""
        self.votes = {}

    def create_embed(self):
        embed = discord.Embed()
        embed.title = "Poll results"
        # If no one has voted yet, show a placeholder
        embed.description = self.results if self.results else "No votes yet..."
        embed.color = discord.Colour(int("FFD700", 16))
        if self.custom and hasattr(self, 'customUser'):
            embed.set_footer(text=f"Custom poll by {self.customUser.name}")
        self.embed = embed
        return embed

    async def update_message(self):
        await self.message.edit(embed=self.create_embed(), view=self)

    async def on_timeout(self):
        await self.finalize_poll("Poll timed out.")

    async def finalize_poll(self, reason_text):
        if self.closed:
            return
        self.closed = True

        final_results = ""
        for key in self.votes.keys():
            for user in self.votes[key]:
                if final_results != "":
                    final_results += '\n'
                
                option_text = self.choices[int(key)]
                if not self.custom:
                    line = f"**{user.name}** would {option_text}"
                else:
                    line = f"**{user.name}** voted for \"{option_text}\""
                
                final_results += line.replace("yourself", "themselves").replace("your", "their").replace("Don't", "not").lower()

        self.results = final_results

        for item in self.children:
            item.disabled = True

        await EDIT_MESSAGE(self.message, f"{self.message.content}\n{reason_text}", embed=self.create_embed(), view=self)

        await asyncio.sleep(1)

        if len(self.users) < 1:
            quantityCheck = "No participation whatsoever."
        elif len(self.users) == 1:
            quantityCheck = "You spoke for everyone else."
        else:
            quantityCheck = "Very interesting choices."

        await REPLY(self.message, quantityCheck)
        
        BUTTONS["status"] = False
        self.stop()

    async def process_click(self, interaction, buttonId, usr):
        if buttonId == "throwclose":
            if usr == self.customUser:
                await DEFER(interaction)
                await self.finalize_poll("Poll was closed manually by the creator.")
            else:
                await INTERACTION(interaction, "Only the creator can close this.", True)
            return

        if usr in self.users:
            await INTERACTION(interaction, "One vote only.", True)
            return
        
        self.users.append(usr)
        self.votes[buttonId].append(usr)
        
        live_results = ""
        for _ in range(len(self.users)):
            if live_results != "":
                live_results += "\n"
            live_results += "Someone voted for..." if self.custom else "Someone would..."
        
        self.results = live_results
        await self.update_message()
        await DEFER(interaction)

    # async def createButtons(self):
    #     @discord.ui.button(label=self.choice1, custom_id = "0", style = discord.ButtonStyle.secondary)
    #     async def B1(self, interaction: discord.Interaction, button: discord.ui.Button):
    #         usr = interaction.user
    #         await self.process_click(interaction, button, usr)

    #     @discord.ui.button(label=self.choice2, custom_id = "1", style = discord.ButtonStyle.secondary)
    #     async def B2(self, interaction: discord.Interaction, button: discord.ui.Button):
    #         usr = interaction.user
    #         await self.process_click(interaction, button, usr)

    #     @discord.ui.button(label=self.choice3, custom_id = "2", style = discord.ButtonStyle.secondary)
    #     async def B3(self, interaction: discord.Interaction, button: discord.ui.Button):
    #         usr = interaction.user
    #         await self.process_click(interaction, button, usr)

    #     @discord.ui.button(label=self.choice4, custom_id = "3", style = discord.ButtonStyle.secondary)
    #     async def B4(self, interaction: discord.Interaction, button: discord.ui.Button):
    #         usr = interaction.user
    #         await self.process_click(interaction, button, usr)
        
    #     await self.createButtons()

class Minigames_Hangman(discord.ui.View):
    def __init__(self, *, timeout=30):
        super().__init__(timeout=timeout)
        self.current = ""
        self.revealed = []
        self.disabled = False
        self.wrong = " "
        self.toolate = True
        self.lifes = 5
        self.status = "<:csSleazel:786328102392954921>"
        self.myword = "q"
        self.cp = None
        self.cl = None
        self.picker = None
        self.alone = False
        self.players = {}
        self.results = ""
        self.duelists = []

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        await EDIT_VIEW_MESSAGE(self.message, f"The hangman's fate is sealed.\n\n`{self.current}`\n\n{self.status}\n\n**Last move:** {self.cp.mention if self.cp else 'Someone'} guessed `{self.cl}`\n\n{('**Custom Hangman created by:** ' + self.picker.mention) if self.picker else ''}", self)

    async def too_late(self):
        if self.toolate:
            await SEND(BUTTONS["channel"], f"Time's up, the answer was: `{str(self.myword)}`.")

        await self.on_timeout()

    async def update_revealed(self, interaction, button):
        self.current = ""
        for i in self.myword:
            if str(i).lower() in self.revealed:
                self.current += str(i).upper()
            else:
                if str(i) != " ":
                    self.current += "-"
                else:
                    self.current += " "

        await EDIT_VIEW_MESSAGE(self.message, f"Keep it going!\n\n`{self.current}`\n\n{self.status}\n\n**Wrong letters used so far:** `{self.wrong}`\n\n**Last move:** {self.cp.mention} guessed `{self.cl}`\n\n{('**Custom Hangman created by:** ' + self.picker.mention) if self.picker else ''}", self)

        if "-" not in self.current:
            # best_user = max(self.players, key=lambda user: len(self.players[user]))
            max_length = max(len(guesses) for guesses in self.players.values())
            best_users = [user.mention for user, letters in self.players.items() if len(letters) == max_length]
            best_users_ids = [user.id for user, letters in self.players.items() if len(letters) == max_length]

            for plr in self.players.keys():
                self.results += f"`{plr.display_name}`: {len(self.players[plr])}\n"

            await INTERACTION(interaction, f"Sleazel was saved, but who contributed the most?: {', '.join(best_users)}\n\n{self.results}", False)

            if len(self.myword) >= 5 and self.lifes == 5 and self.alone:
                # for usrId in best_users_ids:
                if not str(self.cp.id) in list_decoded_entries("Sleazel Saviour"):
                    await add_entry_with_check("Sleazel Saviour", self.cp)

                await asyncio.sleep(1)
                await SEND(BUTTONS["channel"], "It looks like no mistakes were made this round, I'm sure Sleazel can sleep peacefully at night with you around.")

            self.toolate = False
            self.stop()
        else:
            await DEFER(interaction)

    async def update_mistake(self, interaction, button):
        self.status = "<:csSleazel:786328102392954921>"

        for i in range(self.lifes):
            if self.lifes == 1:
                self.status += "🟥"
            elif 2 <= self.lifes <= 3:
                self.status += "🟧"
            else:
                self.status += "🟩"
                
        if self.lifes > 0:
            self.status += "<:csStairbonk:812813052822421555>" 
        else:
            self.status = "<:csPranked:786317086066343936><:csThegun:786629172101513216><:csStairbonk:812813052822421555>" 

        await EDIT_VIEW_MESSAGE(self.message, f"How reckless.\n\n`{self.current}`\n\n{self.status}\n\n**Wrong letters used so far:** `{self.wrong}`\n\n**Last move:** {self.cp.mention} guessed `{self.cl}`\n\n{('**Custom Hangman created by:** ' + self.picker.mention) if self.picker else ''}", self) 

        if self.lifes <= 0:
            await INTERACTION(interaction, f"{interaction.user.mention} used up their last chance. The correct word was: `{self.myword}`", False)

            if EVENTS["Easter"]:
                view = ButtonEgg_Throw(timeout=30)
                view.thrower = None
                view.picker = None
                view.disabled = False

                view.type = "Gun"

                view.channel = BUTTONS["channel"]
                view.toolate = True
                view.message = await SEND_VIEW(BUTTONS["channel"], "The gun shot an egg!", view)

                await view.wait()
                await view.too_late()

            self.toolate = False
            self.stop()
        else:
            await DEFER(interaction)

    async def process_click(self, interaction, button, usr):
        if self.disabled:
            await INTERACTION(interaction, "Too many people are interacting.", True)
            return
        
        if self.duelists and usr not in self.duelists:
            await INTERACTION(interaction, "This game is private.", True)
            return

        self.disabled = True
        if self.alone:
            if usr != self.cp:
                await INTERACTION(interaction, "This user is playing solo.", True)
                self.disabled = False
                return
        else:
            if usr == self.cp:
                await INTERACTION(interaction, "It's someone else's turn now.", True)
                self.disabled = False
                return
            elif self.picker != None and usr == self.picker:
                await INTERACTION(interaction, "You do not deserve this victory.", True)
                self.disabled = False
                return
            else:
                self.cp = usr

        self.cl = str(button.custom_id).upper()

        if usr not in self.players.keys():
            self.players[usr] = []

        if str(button.custom_id).lower() in self.myword:
            button.style = discord.ButtonStyle.green
            button.disabled = True
            self.revealed.append(str(button.custom_id).lower())

            self.players[usr].append(str(button.custom_id).upper())

            await self.update_revealed(interaction, button)
        else:
            self.lifes -= 1

            button.style = discord.ButtonStyle.secondary

            if str(button.custom_id).upper() not in self.wrong:
                self.wrong += str(button.custom_id).upper() + " "

            await self.update_mistake(interaction, button)

        self.disabled = False

    @discord.ui.button(label="A", custom_id = "a",  style = discord.ButtonStyle.blurple)
    async def B1(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="B", custom_id = "b",  style = discord.ButtonStyle.blurple)
    async def B2(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="C", custom_id = "c",  style = discord.ButtonStyle.blurple)
    async def B3(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="D", custom_id = "d",  style = discord.ButtonStyle.blurple)
    async def B4(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="E", custom_id = "e",  style = discord.ButtonStyle.blurple)
    async def B5(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="F", custom_id = "f",  style = discord.ButtonStyle.blurple)
    async def B6(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="G", custom_id = "g",  style = discord.ButtonStyle.blurple)
    async def B7(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="H", custom_id = "h",  style = discord.ButtonStyle.blurple)
    async def B8(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="I", custom_id = "i",  style = discord.ButtonStyle.blurple)
    async def B9(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="J", custom_id = "j",  style = discord.ButtonStyle.blurple)
    async def B10(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="K", custom_id = "k",  style = discord.ButtonStyle.blurple)
    async def B11(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="L", custom_id = "l",  style = discord.ButtonStyle.blurple)
    async def B12(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="M", custom_id = "m",  style = discord.ButtonStyle.blurple)
    async def B13(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="N", custom_id = "n",  style = discord.ButtonStyle.blurple)
    async def B14(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="O", custom_id = "o",  style = discord.ButtonStyle.blurple)
    async def B15(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="P", custom_id = "p",  style = discord.ButtonStyle.blurple)
    async def B16(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="R", custom_id = "r",  style = discord.ButtonStyle.blurple)
    async def B18(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="S", custom_id = "s",  style = discord.ButtonStyle.blurple)
    async def B19(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="T", custom_id = "t",  style = discord.ButtonStyle.blurple)
    async def B20(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="U", custom_id = "u",  style = discord.ButtonStyle.blurple)
    async def B21(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="V", custom_id = "v",  style = discord.ButtonStyle.blurple)
    async def B22(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="W", custom_id = "w",  style = discord.ButtonStyle.blurple)
    async def B23(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="X", custom_id = "x",  style = discord.ButtonStyle.blurple)
    async def B24(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Y", custom_id = "y",  style = discord.ButtonStyle.blurple)
    async def B25(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="Z", custom_id = "z",  style = discord.ButtonStyle.blurple)
    async def B17(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user

        await self.process_click(interaction, button, usr)

class Minigames_TicTacToe(discord.ui.View):
    def __init__(self, *, timeout=30):
        super().__init__(timeout=timeout)
        self.button_mapping = {
            "1": (0, 0),
            "2": (0, 1),
            "3": (0, 2),
            "4": (1, 0),
            "5": (1, 1),
            "6": (1, 2),
            "7": (2, 0),
            "8": (2, 1),
            "9": (2, 2),
        }
        self.pick_messages = [
            "I saw that incoming.",
            "That's cheating.",
            "You can do better.",
            "Little do you know...",
            "Your opponent must be shaking after that move.",
            "Not that one...",
            "How predictable.",
            "Even I could have come up with a better move.",
            "How ironic.",
            "You are two steps ahead, I see.",
            "TOP RIGHT.",
            "Oh no! Anyway.",
            "🤓.",
            "There is no way out of that.",
            "Between you and me, I favor you.",
            "You cannot cheese this game.",
            "I'm watching your every move."
        ]
        self.board = [
            [None, None, None],
            [None, None, None],
            [None, None, None]
        ]
        self.row = None
        self.col = None
        self.letter = None
        self.toolate = True
        self.players = []
        self.assignments = {}
        self.lastplayer = None
        self.turns = 0
        self.duelists = []

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        await EDIT_VIEW_MESSAGE(self.message, "Game over.", self)

    async def too_late(self):
        if self.toolate:
            if len(self.players) < 2:
                await SEND(BUTTONS["channel"], "I was waiting.")
                return
            else:
                await SEND(BUTTONS["channel"], f"{self.lastplayer.mention} won due to the other player forfeiting.")

        await self.on_timeout()

    async def update_board(self, interaction, button):
        self.row, self.col = self.button_mapping.get(button.custom_id)
        self.board[self.row][self.col] = self.letter

        await self.check_content(interaction)

    async def check_content(self, interaction):
        await EDIT_VIEW_MESSAGE(self.message, random.choice(self.pick_messages), self)
        await asyncio.sleep(1)

        if (
            # Check rows
            (self.board[0][0] == self.board[0][1] == self.board[0][2] == self.assignments[interaction.user]) or
            (self.board[1][0] == self.board[1][1] == self.board[1][2] == self.assignments[interaction.user]) or
            (self.board[2][0] == self.board[2][1] == self.board[2][2] == self.assignments[interaction.user]) or
            # Check columns
            (self.board[0][0] == self.board[1][0] == self.board[2][0] == self.assignments[interaction.user]) or
            (self.board[0][1] == self.board[1][1] == self.board[2][1] == self.assignments[interaction.user]) or
            (self.board[0][2] == self.board[1][2] == self.board[2][2] == self.assignments[interaction.user]) or
            # Check diagonals
            (self.board[0][0] == self.board[1][1] == self.board[2][2] == self.assignments[interaction.user]) or
            (self.board[0][2] == self.board[1][1] == self.board[2][0] == self.assignments[interaction.user])
        ):
            # await EDIT_VIEW_MESSAGE(self.message, 'Nicely done.', self)
            await INTERACTION(interaction, f"{interaction.user.mention} won the match.", False)
            self.toolate = False
            self.stop()
        elif (self.turns == 9):
            await INTERACTION(interaction, f"A draw! Lame.", False)
            await asyncio.sleep(1)
            await SEND(CHANNELS["bot-commands"], "We'll settle this next time.")
            self.toolate = False
            self.stop()
        else:
            await DEFER(interaction)

    async def process_click(self, interaction, button, usr):
        if self.duelists and usr not in self.duelists:
            await INTERACTION(interaction, "This game is private.", True)
            return

        if usr not in self.players:
            if len(self.players) == 2:
                await INTERACTION(interaction, "You are too late :bangbang:", True)
                return
            else:
                if len(self.players) == 0:
                    self.assignments[usr] = "X"
                else:
                    self.assignments[usr] = "O"

                self.players.append(usr)
        
        if usr == self.lastplayer:
            await INTERACTION(interaction, "You have already played this turn :interrobang:", True)
            return

        self.lastplayer = usr
        self.turns += 1
        self.letter = self.assignments[usr]

        if self.letter == "X":
            button.style = discord.ButtonStyle.blurple
        else:
            button.style = discord.ButtonStyle.green

        button.label = self.letter
        button.disabled = True

        await self.update_board(interaction, button)


    @discord.ui.button(label="?", row=0, custom_id = "1", style = discord.ButtonStyle.secondary)
    async def B1(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="?", row=0, custom_id = "2", style = discord.ButtonStyle.secondary)
    async def B2(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="?", row=0, custom_id = "3", style = discord.ButtonStyle.secondary)
    async def B3(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="?", row=1, custom_id = "4", style = discord.ButtonStyle.secondary)
    async def B4(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="?", row=1, custom_id = "5", style = discord.ButtonStyle.secondary)
    async def B5(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="?", row=1, custom_id = "6", style = discord.ButtonStyle.secondary)
    async def B6(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="?", row=2, custom_id = "7", style = discord.ButtonStyle.secondary)
    async def B7(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="?", row=2, custom_id = "8", style = discord.ButtonStyle.secondary)
    async def B8(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

    @discord.ui.button(label="?", row=2, custom_id = "9", style = discord.ButtonStyle.secondary)
    async def B9(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        await self.process_click(interaction, button, usr)

# class BurgerButton(discord.ui.View):
#     async def on_timeout(self):
#         for item in self.children:
#             item.disabled = True

#         await EDIT_VIEW_MESSAGE(self.message, 'The burger is dead D:', self)

#     async def too_late(self):
#         if self.toolate:
#             await SEND(BUTTONS['channel'], 'burger over')

#         await self.on_timeout()

#     @discord.ui.button(label="🍔", style = discord.ButtonStyle.blurple)
#     async def pressed(self, interaction: discord.Interaction, button: discord.ui.Button):
#         await INTERACTION(interaction, "🍔", True)

# class CastAgain(discord.ui.View):
#     async def on_timeout(self):
#         for item in self.children:
#             item.disabled = True

#         RIG_DATA["rigType"] = None
#         RIG_DATA["rigChannel"] = None
#         RIG_DATA["message"] = None

#         await EDIT_VIEW_MESSAGE(self.message, self.message.content, self)

#     async def too_late(self) -> None:
#         await self.on_timeout()

#     @discord.ui.button(label="Cast again!", custom_id = "Recast", style = discord.ButtonStyle.primary)
#     async def casting(self, interaction: discord.Interaction, button: discord.ui.Button):
#         usr = interaction.user
#         if usr == RIG_DATA["rigCaster"] and self.message == RIG_DATA["message"]:
            
#             await Rig(RIG_DATA["rigType"], RIG_DATA["rigChannel"], RIG_DATA["rigCaster"])
#             self.stop()
#         else:
#             await INTERACTION(interaction, "You did not cast this rig.", True)

class ButtonGames_ButtonFight(discord.ui.View):
    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        if len(self.users) > 1:
            item.label = f"{self.winning.name} was here"
            await EDIT_VIEW_MESSAGE(self.message, "Not my button anymore.", self)
        else:
            item.label = "Still my button"
            item.style = discord.ButtonStyle.red
            await EDIT_VIEW_MESSAGE(self.message, "I get to keep my button.", self)

    async def too_late(self):
        if len(self.users) <= 1:
            await SEND(BUTTONS["channel"], "Thank you very much.")
        else:
            await SEND(BUTTONS["channel"], f"{self.winning.mention} stole my button after `{self.clicks}` interactions.")

            # if not str(self.winning.id) in list_decoded_entries("Last One"):
            #     await add_entry_with_check("Last One", self.winning)

        await self.on_timeout()

    @discord.ui.button(label="Broken Drone button", style = discord.ButtonStyle.secondary)
    async def pressed(self, interaction: discord.Interaction, button: discord.ui.Button):
        currMsg = ''
        usr = interaction.user
        button.disabled = True

        if usr not in self.users:
            self.users.append(usr)

        if self.clicks >= 20:
            self.step = 2
            self.timeout = 5
            self.tm = 5
        elif self.clicks >= 10:
            self.step = 1
            self.timeout = 15
            self.tm = 15

        if usr == self.winning:
            currMsg = BUTTONS["phase3again"][self.step].format(mention = usr.name, time = round(time.time() + self.tm))
            await EDIT_VIEW_MESSAGE(self.message, currMsg, self)
            await DEFER(interaction)
        else:
            button.label = f"{usr.name} button"
            button.style = discord.ButtonStyle.green
            self.winning = usr
            self.clicks += 1
            currMsg = BUTTONS["phase3new"][self.step].format(mention = usr.name, time = round(time.time() + self.tm))
            
            await EDIT_VIEW_MESSAGE(self.message, currMsg, self)
            await DEFER(interaction)

        await asyncio.sleep(2)
        if (BUTTONS["status"]):
            button.disabled = False
            await EDIT_VIEW_MESSAGE(self.message, currMsg, self)
        
class ButtonEgg_Throw(discord.ui.View):
    def __init__(self, *, timeout=60):
        super().__init__(timeout=timeout)
        self.disabled = False
        self.priority = None
        self.closing = False
        self.picker = []
        self.toolate = True
        self.closing = False

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        # if self.picker != None:
        #     item.label = f"{self.picker.name} took the {self.type} egg"
        #     await EDIT_VIEW_MESSAGE(self.message, f"The {self.type} egg has been taken.", self)
        # else:
        #     item.label = "I will keep it for next time."
        #     item.style = discord.ButtonStyle.red
        #     if self.type == "Mega Secret":
        #         MEGA_SECRET_LAUNCHER["user"] = None
        #     await EDIT_VIEW_MESSAGE(self.message, f"The {self.type} egg is still here...", self)

        if not self.picker:
            for item in self.children:
                item.label = "I will keep it for next time."
                item.style = discord.ButtonStyle.red
            
            if self.type == "Mega Secret":
                MEGA_SECRET_LAUNCHER["user"] = None
            
            await EDIT_VIEW_MESSAGE(self.message, f"The {self.type} egg is still here...", self)
        
        else:
            if self.type == "Misnamed":
                if len(self.picker) > 1:
                    label_text = f"Many people took the {self.type} egg"
                else:
                    label_text = f"{self.picker[0].name} took the {self.type} egg"
            else:
                label_text = f"{self.picker[0].name} took the {self.type} egg"

            for item in self.children:
                item.label = label_text
            
            await EDIT_VIEW_MESSAGE(self.message, f"The {self.type} egg has been taken.", self)

    async def too_late(self):
        if self.toolate:
            if not "827952429290618943" in list_decoded_entries(f"{self.type} Egg"):
                await SEND(self.channel, f"I will treasure the {self.type} egg instead.")

                add_entry(f"{self.type} Egg", "827952429290618943")

                if not self.picker and check_broken_drone_eggs():
                    BUTTONS["easterBrokenDrone"] = True
                    otherView = ButtonEgg_Eggcelent(timeout=86400)

                    otherView.toolate = True
                    otherView.message = await SEND_VIEW(CHANNELS["bot-commands"], "Thank you for helping me get the eggs — you have all been eggcellent! I have a little something, but do not tell Sleazel.", otherView)

                    await otherView.wait()
                    await otherView.too_late()


            if self.type == "Mega Secret":
                MEGA_SECRET_LAUNCHER["user"] = None


        await self.on_timeout()

    async def start_closing(self):
        if not self.closing:
            self.closing = True
            await asyncio.sleep(30)
            self.stop()

    @discord.ui.button(label="🥚", style = discord.ButtonStyle.blurple)
    async def egg(self, interaction: discord.Interaction, button: discord.ui.Button):
        usr = interaction.user
        if self.disabled:
            await INTERACTION(interaction, "Too many people are interacting right now.", True)
            return
        
        if usr.id == self.thrower:
            await INTERACTION(interaction, "You cannot take your own egg.", True)
            await self.start_closing()
            return
        
        if self.priority is not None:
            if usr.id != self.priority:
                await INTERACTION(interaction, "This egg is reserved for a short while.", True)
                return
        
        self.disabled = True
        
        if str(usr.id) in list_decoded_entries(f"{self.type} Egg"):
            await INTERACTION(interaction, "The basket barely has enough space for one egg of each kind.", True)
            self.disabled = False
            await self.start_closing()
            return
        
        await add_egg_with_check(f"{self.type} Egg", usr) 
        if self.type == "Mega Secret":
            MEGA_SECRET_LAUNCHER["user"] = usr.id
        
        
        self.picker.append(usr)
        self.toolate = False

        await INTERACTION(interaction, f"{usr.mention} got the {self.type} egg!", False)

        self.stop()
        # if (usr.id != self.thrower and not self.disabled) and (self.priority is not None and usr.id == self.priority):
        #     self.disabled = True
            
        #     if not str(usr.id) in list_decoded_entries(f"{self.type} Egg"):
        #         self.picker = usr

        #         await add_egg_with_check(f"{self.type} Egg", usr)
        #         if self.type == "Mega Secret":
        #             MEGA_SECRET_LAUNCHER["user"] = usr.id
        #         await INTERACTION(interaction, f"{usr.mention} got the {self.type} egg!", False) 
        #     else:
        #         await INTERACTION(interaction, "This egg... rejects you.", True)
        #         self.disabled = False
        #         return

        #     self.toolate = False
        #     self.stop()
        # else:
        #     await INTERACTION(interaction, "No can do.", True)
        #     return
        
class ButtonEgg_Eggcelent(discord.ui.View):
    def __init__(self, *, timeout=180):
        super().__init__(timeout=timeout)
        self.cantUse = False
        
    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

    async def too_late(self):
        await self.on_timeout()

    @discord.ui.button(label="Take Sleazy Egg", style = discord.ButtonStyle.blurple)
    async def egg(self, interaction: discord.Interaction, button: discord.ui.Button):
        listOfEggs = ""
        usr = interaction.user

        if not self.cantUse:
            self.cantUse = True

            if not str(usr.id) in list_decoded_entries("Sleazy Egg"):
                await add_egg_with_check("Sleazy Egg", usr)

                if usr.id in EGGCELENT_USERS.keys():
                    listOfEggs = ", ".join(f"{egg} Egg" for egg in EGGCELENT_USERS[usr.id])

                    await INTERACTION(interaction, f"{usr.mention}... helped me with the {listOfEggs}. Most eggcelent.", False)
                else:
                    await INTERACTION(interaction, f"{usr.mention}... wasn't especially helpful, but I'll make an eggception.", False)
                
                await asyncio.sleep(5)
            else:
                await INTERACTION(interaction, "Taking the same egg twice is a bit eggxtreme, don't you think?", True)
            
            self.cantUse = False
            
        else:
            await INTERACTION(interaction, "Give me the time to prepare another egg, smh.", True)

class Quiz(discord.ui.View):
    def __init__(self, *, timeout=30):
        super().__init__(timeout=timeout)
        self.started_user = None
        self.joined_user = None
        self.joining_lock = False
        self.duelists = []

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        if QUIZ.get("second-player"):
            from quiz import FORCE_CLOSE_EVENT
            FORCE_CLOSE_EVENT()

        await EDIT_VIEW_MESSAGE(self.message, "Entry no longer available.", self)

    async def too_late(self):
        await self.on_timeout()

    @discord.ui.button(label="Join", style=discord.ButtonStyle.blurple)
    async def join(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.duelists and interaction.user not in self.duelists:
            await INTERACTION(interaction, "This game is private.", True)
            return

        if self.joining_lock:
            await INTERACTION(interaction, "Someone is already joining, you were just a little late.", True)
            return

        if self.joined_user is not None:
            await INTERACTION(interaction, "The slots are full.", True)
            return

        if not QUIZ.get("active") or not QUIZ.get("second-player"):
            await INTERACTION(interaction, "The quiz is inactive.", True)
            return

        if interaction.user == self.started_user:
            await INTERACTION(interaction, "Boring.", True)
            return

        if interaction.user in QUIZZERS:
            await INTERACTION(interaction, "You are already in the quiz.", True)
            return

        self.joining_lock = True
        self.joined_user = interaction.user
        self.children[0].disabled = True

        try:
            self.children[0].label = "Joined"
            self.children[0].style = discord.ButtonStyle.gray
            await EDIT_VIEW_MESSAGE(self.message, f"{interaction.user.mention} joined the quiz! Starting...", self)
            from quiz import JoinQuiz
            await JoinQuiz(interaction.user, interaction.channel, interaction)

        except Exception as exc:
            await INTERACTION(interaction, f"Could not join quiz: {exc}", True)
            self.joined_user = None
            self.children[0].disabled = False
            raise

        finally:
            self.joining_lock = False

class LucidLadders(discord.ui.View):
    def __init__(self, *, timeout=60):
        super().__init__(timeout=timeout)
        self.duelists = []

    async def on_timeout(self):
        editMsg = ""
        if LADDERS.get("status") == "gather":
            from ladders import MG_RESET
            MG_RESET()
            editMsg = "Lucid Ladders gathering timed out and was cancelled."

        for item in self.children:
            item.disabled = True

        await EDIT_VIEW_MESSAGE(self.message, editMsg or "Lucid Ladders is no longer joinable.", self)

    @discord.ui.button(label="Join", style=discord.ButtonStyle.blurple) 
    async def join(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.duelists and interaction.user not in self.duelists:
            await INTERACTION(interaction, "This game is private.", True)
            return

        if interaction.user in MG_PLAYERS:
            await INTERACTION(interaction, "You have already joined Lucid Ladders!", True)
            return
        
        await DEFER(interaction)
        try:
            from ladders import JoinLucidLadders
            await JoinLucidLadders(interaction.user, interaction)
        except Exception as exc:
            await INTERACTION(interaction, f"Could not join Lucid Ladders: {exc}", True)
            raise

    @discord.ui.button(label="Begin", style=discord.ButtonStyle.green)
    async def begin(self, interaction: discord.Interaction, button: discord.ui.Button):
        if LADDERS['status'] == "gather" and interaction.user != self.started_user:
            await INTERACTION(interaction, "You must have started the game with at least 2 partecipants.", True)
            return
        
        await DEFER(interaction)
        try:
            self.children[0].label = "Closed"
            self.children[1].label = "Started"
            for item in self.children:
                item.disabled = True
                item.style = discord.ButtonStyle.gray

            await EDIT_VIEW_MESSAGE(self.message, "Starting...", self)
            from ladders import LucidLaddersProcessMessage
            await asyncio.sleep(1)
            await LucidLaddersProcessMessage(interaction.user, "begin")
        except Exception as exc:
            await INTERACTION(interaction, f"Could not start Lucid Ladders: {exc}", True)
            raise

class MisnamedEgg(discord.ui.View):
    def __init__(self, *, timeout=60):
        super().__init__(timeout=timeout)
        self.type = "Misnamed"
        self.toolate = True
        self.closing = False
        self.disabled = False
        self.guessers = []
        self.winners = []
        self.correct_id = random.randint(1,3)

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        if not self.winners:
            for item in self.children:
                if isinstance(item, discord.ui.Button) and int(item.custom_id) == int(self.correct_id):
                    item.label = "I will keep it for next time."
                item.style = discord.ButtonStyle.red
            
            await EDIT_VIEW_MESSAGE(self.message, f"The {self.type} egg is still here...", self)
        else:
            if len(self.winners) > 1:
                label_text = f"Many people took the {self.type} egg"
            else:
                label_text = f"{self.winners[0].name} took the {self.type} egg"

            for item in self.children:
                if isinstance(item, discord.ui.Button) and int(item.custom_id) == int(self.correct_id):
                    item.label = label_text
                    
            await EDIT_VIEW_MESSAGE(self.message, f"The {self.type} egg has been taken.", self)

    async def too_late(self):
        if self.toolate:
            if not "827952429290618943" in list_decoded_entries(f"{self.type} Egg"):
                await SEND(self.channel, f"I will treasure the {self.type} egg instead.")

                add_entry(f"{self.type} Egg", "827952429290618943")

                if not self.winners and check_broken_drone_eggs():
                    BUTTONS["easterBrokenDrone"] = True
                    otherView = ButtonEgg_Eggcelent(timeout=86400)

                    otherView.toolate = True
                    otherView.message = await SEND_VIEW(CHANNELS["bot-commands"], "Thank you for helping me get the eggs — you have all been eggcellent! I have a little something, but do not tell Sleazel.", otherView)

                    await otherView.wait()
                    await otherView.too_late()

        await self.on_timeout()

    async def start_closing(self):
        if not self.closing:
            self.closing = True
            await asyncio.sleep(30)
            self.stop()

    async def process_click(self, interaction, button):
        usr = interaction.user
        
        if self.disabled:
            await INTERACTION(interaction, "Too many people are interacting right now.", True)
            return
        elif usr in self.guessers:
            await INTERACTION(interaction, "We are done here.", True)
            await self.start_closing()
            return
        
        self.disabled = True
        
        if str(usr.id) in list_decoded_entries(f"{self.type} Egg"):
            await INTERACTION(interaction, "The basket barely has enough space for one egg of each kind.", True)
            self.disabled = False
            await self.start_closing()
            return
        
        self.guessers.append(usr)
        if int(self.correct_id) != int(button.custom_id):
            await INTERACTION(interaction, f"{interaction.user.mention} that was indeed the correct egg, but you had to pick the wrong one.", False)
            self.disabled = False
            return
        
        await add_egg_with_check(f"{self.type} Egg", usr)
        self.toolate = False
        self.winners.append(usr)

        await INTERACTION(interaction, f"{usr.mention} got the {self.type} egg!", False)
        self.disabled = False

        await self.start_closing()

    @discord.ui.button(label="🥚", custom_id = "0", style = discord.ButtonStyle.blurple)
    async def egg_emoji(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, button)

    @discord.ui.button(label="Egg", custom_id = "1", style = discord.ButtonStyle.blurple)
    async def egg(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, button)

    @discord.ui.button(label="Gge", custom_id = "2", style = discord.ButtonStyle.blurple)
    async def gge(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, button)

    @discord.ui.button(label="Bnuuy", custom_id = "3", style = discord.ButtonStyle.blurple)
    async def bnuuy(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, button)
