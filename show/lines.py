"""Everything Valentina says that isn't a question. Each bank is picked from so that nothing comes round again until the rest have had a turn."""
OPEN = [
    "It's time to play! I'm Valentina Vega, and this is Chat Happens!",
    "Lights, hair, and a very large button. I'm Valentina Vega. This is Chat Happens!",
    "You've got a keyboard, and I've got a button. I'm Valentina Vega. This is Chat Happens!",
    "Put the snacks down. No, pick them back up, you'll need them. I'm Valentina Vega. This is Chat Happens!",
]
# {left}: nights left this month
SEASON = [
    ["Twelve questions tonight. You play from the chat. You type A, B, C or D, and that's the whole thing. There's no sign-up, there's no app, there's just you and me.", "Whoever's got the most points on the {last} gets their own puppet. A real one. You design it, we build it, and it lives on this network for good.", "{left}. So let's get you some points."],
    ["Here's how it goes, gorgeous. I ask, and you type one letter in the chat. Right answers are points, and points last all month.", "And at the end of the month, the winner becomes a puppet. Their own puppet, on this network, forever. I've seen people do a lot more for a lot less.", "{left}. I like your chances."],
    ["New here? It takes four seconds to learn. A, B, C or D. One letter, in the chat. Change your mind if you want, I only count the last one.", "Top of the board on the {last} gets turned into a puppet, and that puppet's family. It stays. It gets a name and everything.", "{left}. Fix your hair. Let's go."],
]
PLAYOFF = [["Well, well, well. The month is over, and we've got a tie at the top.", "So tonight, only {names} can win it. Everybody else, play along, and make some noise.", "Whoever does better tonight gets a puppet. Nobody blink."]]
PARTY = [
    ["We've got our winner. It's {name}, and their puppet's in the workshop right now.", "So tonight's just for fun. You still play, I still yell, and nobody's nervous but me.", "The board goes back to zero on the first."],
    ["{name} won the month, so tonight there's nothing on the line but your pride.", "Which, for some of you, is plenty.", "New month, new board, on the first. Use tonight to warm up."],
]
REHEARSAL = [["Now, this one's a rehearsal. The points are pretend, the hair is real.", "You play from the chat. Type A, B, C or D, and I only count the last one you send.", "When we go for real, the winner each month gets turned into their own puppet. So get your practice in."]]
ROUND = {
    "easy": ["{n}. A hundred points.", "{n}, for a hundred. Nice and easy.", "Here comes {nl}. A hundred points, and no pressure. Little bit of pressure.", "{n}. It's worth a hundred, and I believe in you.", "Ready? {n}."],
    "tpn": ["{n}. And this one's for the people who actually watch this network. A hundred and fifty.", "{n}, for a hundred and fifty. Did you watch? I'll know if you didn't watch.", "{n}. A hundred and fifty points, and the answer's been on this channel."],
    "hard": ["{n}. Two hundred points. This is where it gets quiet.", "{n}, for two hundred. Sit up straight.", "{n}. Two hundred points. I had to look this one up, and I have a button.", "{n}, for two hundred. If you know this, tell your mother. She'll be proud."],
    "last": ["This is it. Last question. It's worth three hundred, and it can change everything.", "Last one, for three hundred points. If you're behind, this is your miracle. If you're ahead, I'm so sorry."],
}
FIRST = ["All right. Question one, for a hundred. Let's ease you into it."]
GO = ["Type it in the chat!", "One letter. In the chat. Go!", "You know what to do. A, B, C or D!", "Hit that keyboard!", "Go, go, go!", "Let's see it in the chat!", "Letters, please!"]
WAIT = [
    "Don't look at your phone. I can see you looking at your phone.", "Trust your gut. Not for dinner. For this.", "If you're stuck, pick the one that looks the most embarrassed.", "I know it. I'm not allowed to say it. It's killing me.",
    "You can change your answer. I only count the last one.", "Somebody in there just typed E. There's no E, sweetheart.", "Ask the person next to you. If it's a cat, ask anyway.", "I love this part. I love this part! Everybody's so quiet and so wrong.",
    "Your first answer was probably right. Or it wasn't. I'm no help at all.", "Breathe. It's only a puppet. It's only your entire puppet.", "Wrong answers don't cost you anything. So there's no excuse for being shy.", "I'm going to stand here and look gorgeous while you think.",
    "If you're yelling it at the screen, I can't hear you. Type it, baby.", "Roberto's getting nervous. Roberto's the button.", "Look at them go. Look at all those letters.", "Say it out loud. Now say it like you mean it. Now type it.",
]
TEN = ["Ten seconds!", "Ten seconds, beautiful people!", "Ten seconds. Get it in!", "Ten. Come on, come on!"]
TIME = ["Time! Hands off.", "And that's time!", "Stop! Put the keyboard down.", "Time's up! No more letters.", "That's it! Roberto has spoken."]
# what the house players went for. {l} is the letter
HOUSE = {
    "omar": ["Omar went with {l}. He didn't even look up.", "Omar says {l}, and he'd like it noted that he knew immediately.", "Omar's on {l}. He's already explaining it to somebody.", "{l} for Omar. He sent footnotes.", "Omar says {l}. He sighed first, so you'd know it was easy.", "Omar picked {l} before I finished the question. Rude.", "It's {l} for Omar. He's correcting my grammar while he waits.", "Omar says {l}, and he's got a book open. That's not cheating, that's just Omar.", "{l}, says Omar. He'd like the next one to be harder.", "Omar's going {l}, and he's already bored.", "Omar says {l}. There's a diagram coming, I can feel it.", "{l} from Omar. He says you're welcome."],
    "hank": ["Hank Doubt says {l}. He'd like to see some paperwork on it.", "Hank says {l}, but he isn't happy about it.", "{l} for Hank. He wrote it down, with the time.", "Hank's going with {l}. He says the other three were planted.", "{l}, says Hank. He answered from under a blanket.", "Hank picked {l}. He wants to know who wrote the question, and why now.", "Hank says {l}. He checked the window first.", "It's {l} for Hank, and he's keeping a copy.", "Hank's on {l}. He drew a little map of how he got there.", "{l} from Hank. He whispered it, and I was standing right here.", "Hank says {l}. He says they want you to pick something else.", "Hank went {l}, then asked if this was being recorded."],
    "desire": ["Lady Desire says {l}, and something's burning.", "Lady Desire's on {l}. She had a husband like that once.", "{l}, says Lady Desire. She got flour on the button.", "{l} for Lady Desire. She said it slowly, and I had to sit down.", "Lady Desire went with {l}. She says it felt right, and so did husband number three.", "Lady Desire says {l}. She's answering with a whisk in her hand.", "It's {l} from Lady Desire, and a muffin. She sent over a muffin.", "Lady Desire's on {l}. She didn't read the question. She read the room.", "{l}, says Lady Desire. She winked when she said it. At who? Nobody knows.", "{l} from Lady Desire. She's buttering something while she waits.", "Lady Desire picked {l}. She says never trust a C in the morning, whatever that means.", "Lady Desire says {l}, and she called me sugar."],
    "clyde": ["The Reverend's on {l}. It came to him in a vision.", "Reverend Clyde says {l}! He's got both claws in the air.", "{l} for the Reverend. He typed it with a claw, so let's be patient.", "The Reverend says {l}. He'd like a donation either way.", "{l}, says Reverend Clyde, and he's blessing the keyboard.", "The Reverend went with {l}. He asked for a sign, and it was my exit sign.", "It's {l} for the Reverend. He's already taking credit.", "Reverend Clyde's on {l}, sideways. He does everything sideways.", "The Reverend says {l}, and the choir's not so sure.", "{l} from the Reverend. He got there by shouting.", "Reverend Clyde picked {l}. He says doubt is for people with less hair.", "The Reverend's going {l}, and he'd like an amen."],
}
HOLD = ["Let me give the slow ones a second to land.", "Hold on, the last few are still coming in.", "Let's let those last letters find their way home.", "Nobody panic. I'm still catching letters.", "Give it a second. Some of you type like you're wearing mittens.", "Hold your breath. The last ones are landing now.", "The stragglers are coming in. I see you, stragglers.", "Let it settle. Like a good soup.", "I'm counting. I do it in my head. It's very impressive.", "One moment. There's always somebody with a slow phone.", "Last letters, last letters. In you come.", "Let me just gather these up.", "Wait for it. I said wait for it."]
DRUM = ["The answer is", "And it's", "Here we go. It is", "Show them the board. It's", "The answer, my darlings, is"]
KNEW = ["", "", "Oh, some of you got that.", "I heard that groan.", "I'm proud of at least three of you.", "", "And somebody out there just screamed at a cat.", "", "Don't look at me like that. I just read them.", "", "If you got that one, stand up. Now sit down, you're blocking somebody.", "", "Write that down. It'll come up at a wedding."]
FUN = ["This next one's just for fun. No points. Show off anyway.", "No points on this. It's purely for your ego.", "For fun, for free, for no reason at all. Here's another one."]
NOBODY = [["Let's look at the board. Oh.", "There's nobody on it. There's nobody on it but the puppets!", "So if you type one right letter tonight, just one, you're in first place. I've never given anybody better odds in my life."]]
BOARD = ["Let's look at that board!", "Show me the board, darling.", "Time to see who's been paying attention.", "Let's see who's winning and who's just typing."]
LEAD1 = ["Out in front, with {p} points, it's {a}!", "On top, with {p}, it's {a}. Look at you!", "And leading the whole thing, with {p} points, {a}!"]
LEAD2 = ["{b}'s right behind, with {p}.", "Then it's {b}, with {p}, and breathing down their neck.", "{b}'s in second with {p}. Don't get comfortable, {a}."]
LEAD3 = ["And {c}'s in third.", "{c}'s holding on to third."]
HOUSEUP = ["For the record, the best of my puppets has {p}. It's {h}. Please don't let {h} win. I have to work with them."]
TONIGHT = ["And the best score tonight belongs to {a}, with {p}. Take a bow. I can't see it, but take it."]
BYE = [
    ["That's the game! Thank you for playing, thank you for typing, and thank you for lying about not looking it up.", "I'm Valentina Vega. Same button, same time tomorrow."],
    ["And that's all the questions I've got. I'm Valentina Vega. Go call somebody and tell them a fact.", "I'll see you tomorrow night. Bring your thumbs."],
    ["We're done! Roberto's exhausted. I'm radiant.", "I'm Valentina Vega. Come back tomorrow, and bring somebody you think you can beat."],
]
WON = [["Roberto, hold still. This is the big one.", "The month is over. The points are in. And with {p} points, the winner is...", "{name}!", "You're going to be a puppet! Your own puppet, on The Puppet Network, for good. Somebody get the glitter. Get all the glitter!", "We'll find you in the chat, {name}. Start thinking about hair."]]
TIED = [["So the month's over. I've got the final numbers right here. And I have to tell you, in all my years with this button, this doesn't happen.", "It's a tie. {names}.", "I don't flip coins, and I don't draw names out of a hat. You're coming back tomorrow night, and you're playing for it."]]
BUMP = ["Type A, B, C or D", "Win, and you're a puppet", "The chat plays. The chat wins", "One letter. No sign-up"]
