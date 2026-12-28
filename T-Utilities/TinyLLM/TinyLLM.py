import thumby
import random
import time
import gc

try:
    random.seed(time.ticks_us())
    _ms = time.ticks_ms
except AttributeError:
    _ms = lambda: int(time.time() * 1000)


def S(s):
    return set(s.split())


NB = "Tom Max Sam Ben Leo Jack Finn Luke Noah Owen Eli Ray Cal Jon Kai Gus Hugo Ian Nate Otto Paul Seth Theo Zack Alex Dan Eric Fred Glen Hank Abe Bo Carl Dean Evan Ford Gene Hal Jim Karl Lars Milo Ned Omar Pete Quin Russ Sid Tim Vic Walt".split()
NG = "Mia Lily Anna Emma Zoe Ruby Nora Ella Ivy Rose Amy Beth Cleo Dora Eva Faye Gina Hana Iris June Kate Lola Maya Nina Olive Piper Quinn Rita Sara Tess Abby Bree Cara Dina Elsa Fern Gwen Hope Isla Jade Kira Lena Mara Nell Opal Pia Rue Sue Tara Uma Vera Wren".split()
NAMES = NB + NG
NSET = set([x.lower() for x in NAMES])
HE = S("boy man father brother uncle king prince knight wizard farmer sailor pirate captain fisherman cowboy shepherd grandfather giant sheriff archer sorcerer")
SHE = S("girl woman mother sister aunt queen princess fairy grandmother witch mermaid lady maiden")

M = {
    "LA": "cat dog horse rabbit mouse fox bear wolf pig cow goat sheep deer lion tiger monkey elephant squirrel turtle snake donkey kitten puppy camel zebra giraffe hippo panda kangaroo hamster rat bat seal otter moose buffalo leopard cheetah gorilla koala lizard hedgehog raccoon skunk beaver crab ferret lamb calf foal piglet cub pup hare badger weasel gecko iguana walrus panther lynx jaguar bison yak llama alpaca sloth armadillo porcupine chipmunk gopher mole",
    "BI": "bird owl duck eagle parrot chicken swan crow robin sparrow goose turkey pigeon hawk peacock flamingo penguin ostrich seagull dove canary falcon pelican heron stork cardinal bluebird woodpecker",
    "WA": "fish frog whale shark dolphin octopus jellyfish seahorse lobster starfish clam eel salmon trout stingray",
    "FA": "dragon ghost giant fairy unicorn monster goblin elf troll mermaid phoenix witch centaur pixie gnome ogre sprite genie",
    "PE": "boy girl kid baby child man woman mother father brother sister uncle aunt cousin grandmother grandfather friend neighbor sailor farmer pirate knight prince princess doctor nurse artist painter dancer singer musician writer chef baker teacher student king queen wizard robot driver pilot captain soldier worker waiter judge guard mayor villager stranger hero thief lady fisherman cowboy shepherd miner builder gardener detective scientist engineer athlete player coach clown tailor grocer carpenter plumber sheriff jester archer sorcerer maiden twin photographer reporter lawyer dentist vet cashier barber nanny",
    "NA": "sun moon star cloud wind rain snow fire sea river lake sky storm wave ocean thunder fog ice rainbow breeze mist frost dew sunset sunrise comet planet",
    "TB": "book letter map picture song game story poem note newspaper diary comic magazine card",
    "TO": "ball kite lamp clock key box toy mirror candle flag sword crown phone cup plate bottle basket button coin ring pen paper stone shell feather blanket pillow lantern compass telescope magnet whistle trophy medal vase puzzle marble",
    "TW": "hat coat bag bell rope ladder drum guitar violin piano flute shoe sock scarf glove umbrella boots jacket dress cap mittens",
    "TV": "boat car bike train bus plane ship truck rocket wagon scooter sled canoe helicopter tractor",
    "TF": "chair table desk shelf bench sofa stool cradle",
    "TD": "door window gate",
    "FD": "cake apple pie milk bread soup cookie egg cheese candy pizza cream tea juice rice fruit corn banana orange pear grape peach salad sandwich butter honey sugar noodles popcorn pancake waffle muffin soda lemon berry carrot potato tomato",
    "PL": "house garden park forest city beach school kitchen room street town hill castle bridge market field mountain tree barn farm cave island harbor library shop church tower road desert jungle village valley playground zoo museum hospital station airport bakery yard pond path bed mat cabin lighthouse stable meadow orchard attic cellar balcony fountain pier dock cliff swamp canyon",
    "AA": "happy sad quiet tired afraid angry calm safe hungry brave lonely strong gentle proud wet dirty full surprised sleepy sick busy lazy clever kind shy curious excited nervous bored silly smart careful polite cheerful thirsty weak playful",
    "AD": "sweet soft warm cold bright dark loud fast big small tall old new hot blue heavy light round shiny red green yellow white black empty clean wide deep long short thin thick smooth rough sharp fresh broken pink purple gray brown golden silver little tiny wild",
}
CLN = ("LA", "BI", "WA", "FA", "PE", "NA", "TB", "TO", "TW", "TV", "TF", "TD", "FD", "PL")
CL = {}
for nm in CLN:
    for w in M[nm].split():
        CL[w] = nm
ADJ = S(M["AA"] + " " + M["AD"])
del M

AJX = "happy soft small fast sweet quiet sad hungry tired wild gentle clever lazy shy curious sick busy thirsty brave kind silly smart calm proud lonely cheerful careful strong big little furry playful loud sleepy fluffy cuddly friendly fierce speedy sneaky clumsy graceful patient lively tiny huge shaggy warm grumpy bouncy"
ADJC = {
    "LA": AJX,
    "BI": "small happy fast quiet bright hungry clever curious brave kind silly smart calm proud cheerful careful strong little colorful loud sleepy light gentle shy busy tired lonely playful fluffy graceful patient lively tiny speedy sneaky warm chirpy bouncy friendly",
    "WA": "small happy fast quiet hungry big wet clever brave kind silly smart calm proud cheerful careful strong little shiny slow gentle shy busy tired lonely curious playful graceful patient lively tiny huge sleepy",
    "FA": "big loud fast old bright hungry angry wild kind lonely brave clever gentle strong proud calm curious silly smart cheerful careful shy sleepy tall magic wise tired busy playful ancient mighty shiny patient sneaky",
    "PE": "happy sad quiet tired afraid angry calm safe hungry brave lonely strong gentle proud wet dirty surprised sleepy sick busy lazy clever kind shy curious excited nervous bored silly smart careful polite cheerful thirsty weak tall small old young playful honest patient friendly famous wise poor rich funny generous helpful",
    "NA": "big quiet cold dark bright loud soft warm deep blue wide gentle wild cool heavy light still golden silver pale thick thin",
    "TB": "new old loud quiet sweet big small thick thin long short funny sad dusty torn",
    "TO": "small big new old bright shiny round heavy light red blue golden silver smooth sharp little",
    "TW": "small big new old heavy light shiny red blue black soft warm green yellow",
    "TV": "small big new old fast loud red blue white long heavy light shiny",
    "TF": "small big old new heavy wooden soft hard tall low",
    "TD": "big small old new quiet tall wide wooden heavy open",
    "FD": "sweet warm cold small big new hot fresh sour tasty soft hard juicy",
    "PL": "big small old new quiet tall dark warm cold wide deep clean empty bright busy peaceful green",
}
ACTC = {
    "LA": "run fast,play outside,chase balls,dig holes,sleep in the sun,explore the woods,play hide and seek,jump over logs,splash in puddles,watch the birds,roll in the grass,follow new smells,find tasty snacks,climb small hills",
    "BI": "sing songs,fly high,build nests,chase the wind,watch the clouds,hop and skip,collect twigs,dance in the air,greet the sun,explore the sky,play in the rain",
    "WA": "swim fast,splash around,hide in the weeds,chase bubbles,explore the deep,play with shells,dance in the waves,watch the stars,race the tide",
    "FA": "fly high,tell stories,guard treasure,light up the night,explore old caves,chase the moon,hum old songs,read old books,sit by the fire",
    "PE": "read books,sing songs,play games,build things,paint pictures,help others,cook tasty food,explore new places,tell stories,ride a bike,draw pictures,fix broken things,plant seeds,write letters,bake bread,collect shells,fly kites",
}
ACTP = {
    "LA": "ran in circles,jumped for joy,sniffed the ground,rolled in the grass,listened closely,stretched and yawned,looked around,hid behind a log,wandered off,rested a while,sat very still,chased a leaf,shook off the dust,took a nap",
    "BI": "flapped happily,landed on a branch,sang a happy tune,looked around,hopped along,watched the clouds,rested in a tree,fluffed up,circled high above,preened for a while",
    "WA": "swam in circles,splashed around,hid in the weeds,floated for a while,dived down deep,blew some bubbles,watched the light,rested on a rock",
    "FA": "looked around,rested for a while,glowed softly,hovered nearby,listened closely,smiled a little,sighed a long sigh,waited and watched",
    "PE": "looked around,took a deep breath,smiled and waved,sat down to rest,stopped to think,laughed out loud,walked on,listened closely,hummed a song,stretched and yawned,tied a shoe,waited a while",
}
VRBC = {
    "LA": "ran jumped slept sat waited listened sniffed hid rested played yawned stretched wandered watched looked trotted leaped crept dashed",
    "BI": "flew sang landed hopped rested watched waited sat chirped looked fluttered soared perched glided",
    "WA": "swam splashed hid rested waited dived floated looked circled danced glided",
    "FA": "flew rested waited watched smiled sighed listened looked glowed hovered drifted wandered",
    "PE": "walked ran jumped smiled laughed waited looked nodded sighed listened sat sang danced skipped hurried wandered whispered worked played hummed whistled stepped marched",
}
ADVC = {
    "LA": "quickly slowly quietly happily gently carefully eagerly proudly nervously calmly bravely playfully loudly softly sleepily curiously patiently cheerfully",
    "BI": "quickly slowly quietly happily gently carefully eagerly proudly nervously calmly bravely playfully loudly softly sleepily curiously patiently cheerfully",
    "WA": "quickly slowly quietly happily gently carefully eagerly proudly nervously calmly bravely playfully softly sleepily curiously patiently cheerfully",
    "FA": "quickly slowly quietly gently carefully proudly calmly bravely softly sleepily curiously patiently",
    "PE": "quickly slowly quietly happily gently carefully eagerly proudly nervously calmly bravely playfully loudly softly sleepily curiously politely patiently cheerfully",
}
FLC = {"LA": "happy proud glad calm safe warm excited relieved cheerful pleased thankful brave", "BI": "happy proud glad calm safe warm excited relieved cheerful pleased thankful brave", "WA": "happy proud glad calm safe warm excited relieved cheerful pleased thankful brave", "FA": "happy proud glad calm safe warm excited relieved cheerful pleased thankful brave", "PE": "happy proud glad calm safe warm excited relieved cheerful pleased thankful brave"}
ITV = {
    "TB": "opened it,read it,looked at it,held it up,turned the pages",
    "TO": "held it up,looked at it,turned it over,shook it,rubbed it clean",
    "TW": "tried it on,held it up,looked at it,turned it over,brushed it off",
    "TV": "looked at it,walked around it,touched it,peeked inside it",
    "TF": "looked at it,sat on it,pushed it aside",
    "TD": "looked at it,knocked on it,pushed it open",
    "FD": "smelled it,tasted it,looked at it,sniffed it",
}
PLC = {
    "LA": "forest farm field barn garden park hill pond yard zoo jungle house meadow orchard stable cabin swamp canyon",
    "BI": "garden forest park field hill pond mountain yard tree farm meadow orchard cliff lighthouse",
    "WA": "pond harbor island beach dock pier swamp lighthouse",
    "FA": "castle cave forest tower mountain bridge valley canyon cliff swamp fountain attic cellar",
    "PE": "house town school castle village city park garden kitchen market farm library shop church bakery station harbor museum hospital playground",
}
SND = {}
for x in "dog:barked cat:meowed mouse:squeaked rat:squeaked wolf:howled bear:growled tiger:growled lion:roared horse:neighed donkey:brayed owl:hooted duck:quacked bird:chirped robin:chirped sparrow:chirped crow:cawed parrot:squawked chicken:clucked goose:honked turkey:gobbled pigeon:cooed frog:croaked pig:oinked cow:mooed goat:bleated elephant:trumpeted snake:hissed kitten:meowed puppy:barked sheep:bleated seal:barked monkey:chattered fox:yipped deer:snorted rabbit:thumped hamster:squeaked squirrel:chattered dolphin:clicked whale:sang camel:grunted zebra:neighed giraffe:hummed hippo:grunted".split():
    a, b = x.split(":")
    SND[a] = b
SNDV = list(set(SND.values()))
THC = {"LA": ("forest", "farm", "home", "jungle", "garden", "winter", "desert", "village", "orchard"), "BI": ("sky", "forest", "garden", "orchard"), "WA": ("sea", "river"), "FA": ("castle", "forest"), "PE": ("farm", "sea", "castle", "home", "school", "city", "kitchen", "garden", "village", "circus", "music")}
HPOS = S("brave kind clever gentle strong happy curious shy silly smart cheerful calm careful proud playful polite")
IPOS = S("old new shiny small golden silver red blue round heavy big green yellow black white soft warm")
FPOS = S("sweet warm fresh big small hot tasty juicy")
PLN = "big small old quiet dark warm cold wide deep bright peaceful green clean tall".split()
OPEN = "field hill park beach meadow mountain".split()

TS = """farm|farmer girl boy cowboy shepherd woman|cow pig sheep goat chicken horse duck donkey dog cat|farm barn field|rope hat bell basket key bag|apple egg cheese bread corn
sea|sailor pirate captain fisherman girl boy|parrot cat dog crab seal otter|harbor island beach|map rope flag bell coin key|fish bread apple
castle|knight princess prince wizard king queen girl boy|dragon unicorn horse owl cat dog fairy|castle tower bridge cave|sword crown key lamp map book|cake apple bread
home|girl boy mother father baby child|cat dog kitten puppy rabbit hamster bird|house kitchen room yard|toy ball book lamp key clock|cake cookie milk soup pizza
school|girl boy teacher student kid|cat dog rabbit bird hamster|school playground library|book map pen ball bag clock|apple sandwich cookie
city|girl boy driver baker doctor pilot artist|cat dog pigeon mouse bird|city market shop station library bakery|key phone map bag bike coin|pizza pie sandwich cake
forest|girl boy wizard fairy elf|fox bear wolf deer owl squirrel rabbit mouse|forest cave pond path|map lamp rope key basket hat|apple egg corn
sky|pilot girl boy|bird eagle parrot swan crow pigeon|mountain hill field|kite flag bell map key|apple bread
music|singer musician dancer girl boy artist clown|cat dog bird mouse parrot|school town market park|guitar drum violin piano flute bell|cake cookie tea
kitchen|chef baker girl boy|cat dog mouse|kitchen bakery house|cup plate basket bottle key book|pie cake bread soup egg pizza
jungle|girl boy scientist|monkey elephant lion tiger zebra giraffe parrot|jungle valley desert|map rope lamp hat key|banana fruit
garden|girl boy gardener|rabbit bird hamster cat dog squirrel|garden pond yard|hat basket rope key bell|apple pear peach corn
winter|girl boy man woman|bear fox owl wolf deer rabbit|mountain cabin valley|scarf hat coat lamp rope|soup tea cookie
desert|girl boy scientist man|camel snake lizard fox hawk|desert valley village|map rope lamp hat bottle|fruit bread
circus|clown girl boy dancer|monkey elephant lion horse dog parrot|town market park|drum flag bell hat ball|candy popcorn cake
village|farmer baker girl boy woman man|dog cat goat chicken cow|village market church|bell basket key bag rope|bread cheese egg apple
orchard|gardener farmer girl boy|bird squirrel rabbit hedgehog|orchard garden field|basket ladder hat rope bell|apple pear peach
river|fisherman girl boy|duck frog otter beaver|pond bridge dock|rope basket bottle map|fish bread apple"""
SCS = """farm|fence tree pond haystack windmill stream wagon gate bush rock hill flower cloud path
sea|rock wave shell boat gull cloud sail island lighthouse net crab cliff sand
castle|wall tower flag bridge gate torch banner stair garden hill moat stone door
home|garden fence tree flower window door swing path lamp roof chimney bench cat
school|fence tree swing bench bell flag yard door window slide ball path bike
city|bus shop sign lamp bridge tower park bench car clock street fountain train
forest|tree rock stream bush log stump flower mushroom path cave nest fern berry
sky|cloud bird kite plane star sun rainbow hill mountain tree wind moon
music|stage drum guitar flag lamp chair curtain bell piano flute star door
kitchen|table pot pan oven shelf window chair plate cup basket stove sink
jungle|vine tree river rock flower parrot fern cave hill path log pond
garden|flower tree bench pond fence bush path rock bee butterfly pot gate
winter|snow tree rock hill cabin fire fence lamp path pond sled star
desert|rock cactus dune hill sun cloud tent path well star wind
circus|tent flag drum ball hoop cart lamp bench sign clown star ladder
village|well fence bell church shop bridge tree market hill road barn lamp
orchard|tree apple basket ladder fence bee path hill flower bird pond cart
river|bridge rock boat log reed bank fish tree path bird dock net"""
PPS = "farm:on barn:in field:in harbor:at island:on beach:at castle:in tower:in bridge:on cave:in house:in kitchen:in room:in yard:in school:at playground:at library:in city:in market:at shop:in station:at bakery:at forest:in pond:near path:on mountain:on hill:on town:in park:in jungle:in valley:in desert:in garden:in zoo:at village:in street:on road:on museum:at hospital:at airport:at church:in cabin:in lighthouse:in stable:in meadow:in orchard:in attic:in cellar:in dock:at pier:on cliff:on swamp:in canyon:in fountain:near balcony:on"
THT = {}
for ln in TS.split("\n"):
    p = ln.split("|")
    THT[p[0]] = [x.split() for x in p[1:]]
THN = tuple(THT)
del TS
SCN = {}
for ln in SCS.split("\n"):
    p = ln.split("|")
    SCN[p[0]] = p[1].split()
del SCS
PP = {}
for x in PPS.split():
    a, b = x.split(":")
    PP[a] = b
del PPS

PRO_M = S("he him his himself")
PRO_F = S("she her hers herself")
PRO_N = S("it its itself")
PROS = PRO_M | PRO_F | PRO_N | S("they them their we us our you your i me my mine")
OPNS = S("once there then later soon suddenly finally today yesterday tomorrow when after before long ago one")
DETX = S("the a an this that these those some every each")
PRPS = S("in on at to by with from under over near behind through into of for")
CNJS = S("and but so or because if while")
BEV = S("is are was were be been am has have had do did does will would can could should")
VPAST = {"run": "ran", "ran": "ran", "walk": "walked", "walked": "walked", "jump": "jumped", "jumped": "jumped", "fly": "flew", "flew": "flew", "swim": "swam", "swam": "swam", "dance": "danced", "danced": "danced", "sing": "sang", "sang": "sang", "sleep": "slept", "slept": "slept", "laugh": "laughed", "laughed": "laughed", "smile": "smiled", "smiled": "smiled", "play": "played", "played": "played", "climb": "climbed", "climbed": "climbed"}
COMV = S("go went come came see saw find found take took make made open opened look looked like liked love loved want wanted eat ate drink drank read write wrote draw drew help helped give gave tell told ask asked say said think thought know knew feel felt get got put sit sat stand stood")
HADJS = "brave kind clever gentle strong happy curious shy silly smart cheerful".split()
ITADJ = "old shiny small golden silver red blue round heavy".split()
TP = ("The next day", "A week later", "Soon after", "That evening", "One morning", "Later that week", "A few days later", "Early next morning")
SHEL = "barn house cave castle shop library school kitchen tower bakery station cabin stable".split()
FP = "market bakery shop".split()
GP = "park hill pond bridge garden forest field barn house".split()
BUILD = {"boat": "big small red blue", "kite": "red blue yellow big", "house": "big small little warm", "bridge": "long strong small", "castle": "big tall old"}
FW2 = S("the a an and to was it they in on at of he she i")

QUESTS = {
    "I": (("Once there was {HI}.", "There once lived {HI}.", "Long ago there lived {HI}.", "{HI} lived {AT}."), ("{N} loved {PL}.", "{PL} was {PA}.", "{N} liked to explore.", "{N} liked to {ACT}.", "{N} spent every day {AT}.")),
    "M": (
        ("{T} {N} met {AF}.",),
        ("{F} was lost.", "{F} looked very sad.", "{F} was alone and sad."),
        ("{N} wanted to help {F}.", "{N} decided to help {F}."),
        ("They walked through {PL}.", "They looked all over {PL}.", "They saw {SC} along the way."),
        ("At last they found the way home.", "At last they found {F}'s home."),
        ("{F} was so happy.", "{F} jumped for joy.", "{F} gave {o} a big hug.", "{F} {SND} {FAD}."),
        ("From that day they were friends.", "Now they were best friends."),
    ),
    "L": (
        ("{T} {F} was sad.", "{T} {F} looked worried."),
        ("{F} lost {I}.", "{F} could not find {I}."),
        ("{N} wanted to help {F}.", "{N} decided to look for it."),
        ("They looked {SP}.", "First they looked {SP}.", "They looked {SP} first.", "On the way {H} saw {SC}."),
        ("It was not there.", "Nothing was there.", "The {i} was not there."),
        ("Then {H} looked {SP2}.", "Next they looked {SP2}."),
        ("{H} found the {i} there.", "They saw the {i} there."),
        ("{F} was so happy.", "{F} thanked {o}.", "{F} hugged {o}.", "{F} {SND} {FAD}."),
        ("They were good friends.", "{N} felt proud."),
    ),
    "T": (
        ("{T} {N} found {I}.",),
        ("{H} {IU}.", "It was old and dusty."),
        ("It showed the way to {D}.", "It showed a path to {D}."),
        ("{N} and {F} followed the map.", "{N} and {F} set off {TO}."),
        ("The way was long.", "It was a long walk.", "The sun was hot.", "{H} {V} {AD}.", "They passed {SC} on the way."),
        ("At last they came to {D}.", "At last they reached {D}."),
        ("{D} was {PA}.", "{D} was old and quiet."),
        ("They found a big chest.", "Behind a rock was a chest."),
        ("{N} opened it.", "They opened it together."),
        ("It was full of gold.", "It was full of shiny coins."),
        ("They shared the gold.", "They were rich and happy."),
    ),
    "S": (
        ("Suddenly dark clouds filled the sky.", "Suddenly the wind began to blow."),
        ("{N} and {F} ran {TO}.", "{N} and {F} hurried {TO}."),
        ("The rain fell hard.", "Thunder shook the ground.", "The wind blew hard."),
        ("Inside it was warm and dry.", "They sat and waited.", "{H} {AP}."),
        ("After a while the rain stopped.", "Soon the storm was over."),
        ("The sun came out again.", "A rainbow filled the sky."),
        ("{N} smiled at {F}.", "They felt safe and happy."),
    ),
    "H": (
        ("{T} {N} was very hungry.", "{T} {N} felt very hungry."),
        ("{H} went {TO}.", "{H} walked {TO}."),
        ("There was {FOA}.", "{H} saw {FOA}."),
        ("{H} bought it.", "{H} paid for it."),
        ("{H} ate it all.", "{H} ate it slowly."),
        ("It was very good.", "It tasted great."),
        ("Now {h} was full.", "{N} felt {FL} and full."),
    ),
    "B": (
        ("{T} {N} wanted to build {I}.",),
        ("{H} found some wood and rope.", "{H} got wood and rope."),
        ("{F} came to help.", "{F} wanted to help too."),
        ("They worked all day.", "They worked very hard."),
        ("It was not easy.", "Sometimes it was hard."),
        ("At last the {i} was ready.", "At last it was done."),
        ("It looked great.", "It looked just right."),
        ("{N} and {F} were proud.", "They cheered and smiled."),
    ),
    "R": (
        ("{T} {F} got stuck {SP}.", "{T} {F} was stuck {SP}."),
        ("{F} could not get out.", "{F} was too scared to move."),
        ("{N} heard {F} cry for help.", "{N} came to help."),
        ("{H} found a long rope.", "{H} got a strong rope."),
        ("{H} pulled and pulled.", "{H} pulled with all {p} strength."),
        ("At last {F} was free.", "Soon {F} was safe again."),
        ("{F} gave {o} a big hug.", "{F} said thank you.", "{F} {SND} {FAD}."),
        ("{N} felt like a hero.", "They went home together."),
    ),
    "P": (
        ("Today was {F}'s birthday.", "It was {F}'s birthday."),
        ("{N} wanted to make it special.", "{N} had a big plan."),
        ("{H} baked a big cake.", "{H} made a big cake."),
        ("{H} hung bright balloons.", "{H} hung bright flags."),
        ("Then {F} came in.", "At noon {F} came in."),
        ("Everyone sang a happy song.", "They sang a happy song."),
        ("{F} blew out the candles.", "{F} made a wish."),
        ("It was the best day ever.", "They had so much fun."),
    ),
    "C": (
        ("{T} {N} saw a tall mountain.", "{T} {N} saw a big hill."),
        ("{N} and {F} wanted to climb it.", "{N} wanted to climb it."),
        ("The path was steep.", "The path was rocky."),
        ("They climbed higher and higher.", "They climbed all morning."),
        ("{F} was tired.", "{N} was tired too.", "{H} {AP}."),
        ("They took a short rest.", "They sat and had a snack."),
        ("At last they reached the top.", "Soon they stood on top."),
        ("The view was amazing.", "They saw the whole world."),
    ),
    "K": (
        ("{T} {N} had a new kite.", "{T} {N} made a red kite."),
        ("The wind was strong.", "It was a windy day."),
        ("{N} and {F} went {TO}.", "{N} and {F} ran {TO}."),
        ("{N} held the string tight.", "The kite rose up fast."),
        ("It went higher and higher.", "It danced in the sky."),
        ("Suddenly the string broke.", "Then the wind pulled it away."),
        ("{F} ran after it.", "They ran after it."),
        ("At last they caught the kite.", "Soon they found it in a tree."),
        ("They laughed and laughed.", "{N} was happy again."),
    ),
    "G": (
        ("{T} {N} planted a small seed.", "{T} {N} planted some seeds."),
        ("{F} watered it every day.", "{N} watered it every day."),
        ("Days went by.", "Weeks passed slowly."),
        ("A tiny green leaf appeared.", "A small sprout came up."),
        ("It grew taller and taller.", "It grew bigger each day."),
        ("At last it had a flower.", "Soon it had red fruit."),
        ("{N} and {F} smiled proudly.", "They were so proud."),
    ),
    "N": (
        ("That night {N} could not sleep.", "That night {F} could not sleep."),
        ("{N} looked up at the sky.", "{N} sat by the window."),
        ("The stars were bright.", "The moon was big and round."),
        ("A star fell slowly.", "A shooting star went by."),
        ("{N} made a wish.", "{N} closed {p} eyes and wished."),
        ("Then {h} felt sleepy.", "Soon {h} was fast asleep."),
        ("It was a lovely night.", "It was a good night."),
    ),
    "F": (
        ("{T} {N} went fishing.", "{T} {N} and {F} went fishing."),
        ("They sat by the water.", "They sat near the pond."),
        ("It was quiet and calm.", "The water was still."),
        ("Something pulled the line.", "Then the line moved."),
        ("{N} pulled it up.", "{N} pulled hard."),
        ("It was a big fish.", "It was a shiny fish."),
        ("They let it go.", "They took it home."),
        ("It was a fun day.", "They had a great time."),
    ),
}


def cn(s, sep):
    return len(s.split(sep)) if s else 0


PAR = 0
for w in CL:
    c = CL[w]
    PAR += cn(ADJC.get(c, ""), " ") + cn(PLC.get(c, ""), " ") + cn(VRBC.get(c, ""), " ") + cn(ADVC.get(c, ""), " ") + cn(FLC.get(c, ""), " ")
    PAR += cn(ACTC.get(c, ""), ",") + cn(ACTP.get(c, ""), ",") + cn(ITV.get(c, ""), ",")
for v in THT.values():
    for x in v:
        PAR += len(x)
for v in SCN.values():
    PAR += len(v)
PAR += len(NAMES) + len(PP) + len(VPAST) + len(TP) + len(CL) + len(SND)
for q in QUESTS.values():
    for stp in q:
        for v in stp:
            PAR += len(v.split())
for nm in (PROS, OPNS, DETX, PRPS, CNJS, BEV, COMV):
    PAR += len(nm)
gc.collect()

TC = ""
THH = []
TFR = []
TPL = []
TIT = []
TFD = []
HNO = ""
HN = ""
HP = "he"
HO = "him"
HADJ = ""
SET = ""
PIT = None
FN = ""
FNO = ""
FHAS = False
QN = "I"
QS = 0
CHAP = 0
LQ = ""
ISEEN = False
USED = []
IT = ""
ITA = ""
DST = ""
SP1 = ""
SP2 = ""
FOOD = ""
FADJ = ""
fi = False

CMD = ("SPC", "DEL", "GO")
CX = (0, 19, 38)
CW = (19, 19, 12)
ROWS = ("qwertyuiop", "asdfghjkl'", "zxcvbnm")
W = 11
MAXLEN = 24
STARS = [[random.randint(0, 71), random.randint(0, 30), random.randint(1, 3)] for i in range(16)]

txt = ""
L = [""]
total = 0
shown = 0
off = 0
ctx = []
fq = []
fpq = []
fcq = []
cand = []
chw = ""
gen = False
thk = False
jv = [""]
jn = 0
jb = None
msel = 0
text = ""
kr = 0
kc = 0
scr = 0
wp = 72
tick = 0
tk = 0
tk0 = 0
ts = _ms()
tend = ts
wb = False
sph = [0] * 22


def ch(c):
    return c[random.randint(0, len(c) - 1)]


def sing(w):
    if w in CL or len(w) < 4:
        return w
    if w.endswith("ies") and w[:-3] + "y" in CL:
        return w[:-3] + "y"
    if w.endswith("es") and w[:-2] in CL:
        return w[:-2]
    if w.endswith("s") and w[:-1] in CL:
        return w[:-1]
    return w


def kind(w):
    if w in PROS:
        return "PRO"
    if w in OPNS:
        return "OPN"
    if w in DETX:
        return "DET"
    if w in PRPS:
        return "PRP"
    if w in CNJS:
        return "CNJ"
    if w in VPAST or w in COMV or w in BEV:
        return "VRB"
    w = sing(w)
    c = CL.get(w)
    if c in ("LA", "BI", "WA", "FA", "PE"):
        return "WHO"
    if c == "PL":
        return "LOC"
    if c in ("TB", "TO", "TW", "TV", "TF", "TD"):
        return "OBJ"
    if c == "FD":
        return "FOD"
    if c == "NA":
        return "NAT"
    if w in ADJ:
        return "MOD"
    if w in NSET:
        return "NAM"
    if w.endswith("ly"):
        return "ADV"
    if len(w) > 4 and (w.endswith("ing") or w.endswith("ed")):
        return "VRB"
    return "NAM"


def wrap(s):
    ws = []
    for x in s.split():
        while len(x) > W:
            ws.append(x[:W])
            x = x[W:]
        ws.append(x)
    res = []
    cu = ""
    for x in ws:
        if not cu:
            cu = x
        elif len(cu) + 1 + len(x) <= W:
            cu += " " + x
        else:
            res.append(cu)
            cu = x
    if cu:
        res.append(cu)
    return res or [""]


def tot(ls):
    c = 0
    for s in ls:
        c += len(s) + 1
    return c


def setx():
    global L, total
    L = wrap(txt)
    total = tot(L)


def feed(w, cap=False, adv=True):
    global txt, shown, off
    if len(txt) > 300:
        txt = txt[130:]
        i = txt.find(" ")
        if i >= 0:
            txt = txt[i + 1:]
        setx()
    if adv:
        shown = total
    if w[:1] in "aeiou":
        if txt.endswith(" a") or txt == "a" or txt.endswith(" A") or txt == "A":
            txt += "n"
    if cap:
        w = w[:1].upper() + w[1:]
    txt = (txt + " " + w) if txt else w
    setx()
    off = 0


def tk_(w, alts=None):
    if not alts:
        return (w, [(w, 100)], 100)
    p1 = random.randint(45, 85)
    al = [x for x in alts if x != w]
    c = [(w, p1)]
    rem = 100 - p1
    if al:
        a1 = ch(al)
        p2 = rem * random.randint(55, 70) // 100
        c.append((a1, p2))
        al2 = [x for x in al if x != a1]
        if al2:
            c.append((ch(al2), rem - p2))
    return (w, c, p1)


def hcls():
    return CL.get(HNO, "PE")


def fcls():
    return CL.get(FNO, "PE")


def phr(s):
    return [tk_(x) for x in s.split()]


def slot(nm):
    global fi
    if nm == "N":
        return [tk_(HN, NAMES)]
    if nm == "H":
        if random.randint(0, 1):
            return [tk_(HN, NAMES)]
        return [tk_(HP)]
    if nm == "h":
        return [tk_(HP)]
    if nm == "o":
        return [tk_(HO)]
    if nm == "p":
        return [tk_("his" if HP == "he" else "her")]
    if nm == "F":
        return [tk_(FN, NAMES)]
    if nm == "AF":
        return [tk_("a"), tk_(FNO, TFR), tk_("named"), tk_(FN, NAMES)]
    if nm == "HI":
        return [tk_("a"), tk_(HADJ, HADJS), tk_(HNO, THH), tk_("named"), tk_(HN, NAMES)]
    if nm == "HA":
        return [tk_("a"), tk_(HADJ, HADJS), tk_(HNO, THH)]
    if nm == "ACT":
        return phr(ch(ACTC.get(hcls(), ACTC["PE"]).split(",")))
    if nm == "AP":
        return phr(ch(ACTP.get(hcls(), ACTP["PE"]).split(",")))
    if nm == "V":
        v = VRBC.get(hcls(), VRBC["PE"]).split()
        return [tk_(ch(v), v)]
    if nm == "AD":
        v = ADVC.get(hcls(), ADVC["PE"]).split()
        return [tk_(ch(v), v)]
    if nm == "FAD":
        v = ADVC.get(fcls(), ADVC["PE"]).split()
        return [tk_(ch(v), v)]
    if nm == "SND":
        return [tk_(SND.get(FNO, "called"), SNDV)]
    if nm == "FL":
        v = FLC.get(hcls(), FLC["PE"]).split()
        return [tk_(ch(v), v)]
    if nm == "SC":
        v = SCN.get(TC, SCN["farm"])
        return [tk_("a"), tk_(ch(v), v)]
    if nm == "PA":
        a1 = ch(PLN)
        a2 = ch([x for x in PLN if x != a1])
        return [tk_(a1, PLN), tk_("and"), tk_(a2, PLN)]
    if nm == "IU":
        v = ITV.get(CL.get(IT, "TO"), ITV["TO"]).split(",")
        return phr(ch(v))
    if nm == "I":
        if ISEEN:
            return [tk_("the"), tk_(IT, TIT)]
        fi = True
        return [tk_("a"), tk_(ITA, ITADJ), tk_(IT, TIT)]
    if nm == "i":
        return [tk_(IT)]
    if nm == "PL":
        return [tk_("the"), tk_(SET, TPL)]
    if nm == "AT":
        return [tk_(PP.get(SET, "in")), tk_("the"), tk_(SET, TPL)]
    if nm == "D":
        return [tk_("the"), tk_(DST, TPL)]
    if nm == "TO":
        return [tk_("to"), tk_("the"), tk_(DST, TPL)]
    if nm == "SP":
        return [tk_(PP.get(SP1, "near")), tk_("the"), tk_(SP1, TPL)]
    if nm == "SP2":
        return [tk_(PP.get(SP2, "near")), tk_("the"), tk_(SP2, TPL)]
    if nm == "FOA":
        return [tk_("a"), tk_(FADJ), tk_(FOOD, TFD)]
    if nm == "T":
        if CHAP <= 1:
            return [tk_("One"), tk_("day")]
        return [tk_(x) for x in ch(TP).split()]
    return []


def fill(tpl):
    res = []
    for t in tpl.split():
        if t[0] == "{":
            j = t.index("}")
            r = slot(t[1:j])
            sf = t[j + 1:]
            if sf and r:
                w0, c0, p0 = r[-1]
                r[-1] = (w0 + sf, [(w0 + sf, c0[0][1])] + c0[1:], p0)
            res += r
        else:
            res.append(tk_(t))
    return res


def cscore(tpl, ws):
    s = random.randint(0, 20) / 10.0
    if tpl in USED:
        s -= 8
    n = len(ws)
    if 3 <= n <= 9:
        s += 3
    elif n > 10:
        s -= 6
    for w in ws:
        if w.lower() in ctx and w.lower() not in FW2:
            s -= 1.5
    return s


def plan(vs):
    global jv, jn, jb, thk
    jv = vs
    jn = 0
    jb = None
    thk = True


def think():
    global thk, jn, jb, gen, fq, fpq, fcq, ts, tk0, fi, ISEEN
    tpl = ch(jv)
    fi = False
    toks = fill(tpl)
    sc = cscore(tpl, [x[0] for x in toks])
    if jb is None or sc > jb[0]:
        jb = (sc, tpl, toks, fi)
    jn += 1
    if jn >= 8:
        toks = jb[2]
        fq = [x[0] for x in toks] + ["."]
        fpq = [x[2] for x in toks] + [100]
        fcq = [x[1] for x in toks] + [[(".", 100)]]
        USED.append(jb[1])
        if len(USED) > 10:
            del USED[0]
        if jb[3]:
            ISEEN = True
        jb = None
        thk = False
        gen = True
        ts = _ms()
        tk0 = tk
        gc.collect()


def go(s):
    global scr, wp
    scr = s
    wp = 0


def newname(avoid):
    n = ch(NAMES)
    while n == avoid:
        n = ch(NAMES)
    return n


def initstory(th, hno, hn, setn, hadj, pit, g):
    global TC, THH, TFR, TPL, TIT, TFD, HNO, HN, HP, HO, HADJ, SET, PIT, FN, FNO, FHAS, QN, QS, CHAP, LQ, ISEEN, USED
    TC = th
    THH, TFR, TPL, TIT, TFD = THT[th][0], THT[th][1], THT[th][2], THT[th][3], THT[th][4]
    HNO = hno or ch(THH)
    if hn:
        g = "he" if hn in NB else ("she" if hn in NG else ch(("he", "she")))
    elif not g:
        if HNO in HE:
            g = "he"
        elif HNO in SHE:
            g = "she"
        else:
            g = ch(("he", "she"))
    HN = hn or ch(NB if g == "he" else NG)
    HP = g
    HO = "him" if g == "he" else "her"
    pool = [x for x in ADJC.get(CL.get(HNO, "PE"), "").split() if x in HPOS] or HADJS
    HADJ = hadj or ch(pool)
    SET = setn or ch(TPL)
    PIT = pit
    FN = ""
    FNO = ""
    FHAS = False
    QN = "I"
    QS = 0
    CHAP = 0
    LQ = ""
    ISEEN = False
    USED = []


def newquest():
    global QN, QS, CHAP, LQ, IT, ITA, ISEEN, DST, SP1, SP2, FOOD, FADJ, FN, FNO, FHAS, PIT
    CHAP += 1
    if not FHAS:
        q = "M"
    else:
        q = ch([x for x in ("L", "T", "S", "H", "B", "R", "P", "C", "K", "G", "N", "F") if x != LQ])
    LQ = q
    QN = q
    QS = 0
    ISEEN = False
    if q == "M":
        fr = [x for x in TFR if x != HNO] or TFR
        FNO = ch(fr)
        FN = newname(HN)
        FHAS = True
    elif q == "L":
        IT = PIT or ch(TIT)
        PIT = None
        pool = [x for x in ADJC.get(CL.get(IT, "TO"), "").split() if x in IPOS] or ITADJ
        ITA = ch(pool)
        sp = list(set(TPL + GP))
        SP1 = ch(sp)
        SP2 = ch([x for x in sp if x != SP1])
    elif q == "T":
        IT = "map"
        ITA = ch(("old", "dusty", "torn"))
        pl = [x for x in TPL if x != SET] or GP
        DST = ch(pl)
    elif q == "S":
        pl = [x for x in TPL if x in SHEL] or SHEL
        DST = ch(pl)
    elif q == "H":
        pl = [x for x in TPL if x in FP] or FP
        DST = ch(pl)
        FOOD = ch(TFD)
        FADJ = ch([x for x in ADJC["FD"].split() if x in FPOS])
    elif q == "R":
        sp = list(set(TPL + GP))
        SP1 = ch(sp)
    elif q == "K":
        pl = [x for x in TPL if x in OPEN] or OPEN
        DST = ch(pl)
    elif q == "B":
        IT = ch(list(BUILD))
        ITA = ch(BUILD[IT].split())


def pickstep():
    global QS
    if QS >= len(QUESTS[QN]):
        newquest()
    v = QUESTS[QN][QS]
    QS += 1
    return v


def begin(s):
    global txt, shown, off, ctx, cand, chw, wb, sph, tend, gen, fq, QS
    ws = [sing(x) for x in s.lower().split()]
    th = None
    for x in ws:
        for nm in THN:
            v = THT[nm]
            if x in v[0] or x in v[1] or x in v[2] or x in v[3] or x in v[4]:
                th = nm
                break
        if th:
            break
    hno = hn = setn = hadj = pit = g = None
    mode = ""
    w = ""
    if len(ws) == 1:
        w = ws[0]
        k = kind(w)
        if k == "WHO":
            hno = w
            mode = "who"
        elif k == "NAM":
            hn = w[:1].upper() + w[1:]
            mode = "nam"
        elif k == "LOC":
            setn = w
            mode = "loc"
        elif k == "OBJ":
            pit = w
            mode = "obj"
        elif k == "FOD":
            mode = "fod"
        elif k == "NAT":
            mode = "nat"
        elif k == "MOD":
            hadj = w
            mode = "mod"
        elif k == "PRO":
            if w in PRO_M:
                g = "he"
                mode = "pro"
            elif w in PRO_F:
                g = "she"
                mode = "pro"
            elif w in PRO_N:
                mode = "pron"
            else:
                mode = "once"
        elif k == "OPN":
            mode = "opn"
        elif k == "DET":
            mode = "det"
        elif k == "PRP":
            mode = "prp"
        elif k == "VRB":
            mode = "vrb" if w in VPAST else "once"
        elif k == "ADV":
            mode = "adv"
        else:
            mode = "once"
    elif ws:
        mode = "multi"
        for x in ws:
            k = kind(x)
            if k == "WHO" and not hno:
                hno = x
            elif k == "LOC" and not setn:
                setn = x
            elif k == "OBJ" and not pit:
                pit = x
            elif k == "MOD" and not hadj:
                hadj = x
    if not th:
        if hno and CL.get(hno) in THC:
            th = ch(THC[CL[hno]])
        else:
            th = ch(THN)
    if mode == "pron":
        hno = ch(THT[th][1])
    initstory(th, hno, hn, setn, hadj, pit, g)
    seed = []
    conts = [""]
    p0 = 1
    if mode == "who":
        seed = ["the", HNO]
        conts = ["was named {N}"]
    elif mode == "nam":
        seed = [HN]
        conts = ["was {HA}"]
    elif mode == "loc":
        seed = ["the", SET]
        conts = ["was {PA}"]
        p0 = 0
    elif mode == "obj":
        seed = ["a", PIT]
        conts = ["lay on the floor"]
        p0 = 0
    elif mode == "fod":
        seed = ["the", w]
        conts = ["looked very good"]
        p0 = 0
    elif mode == "nat":
        seed = ["the", w]
        conts = ["was beautiful"]
        p0 = 0
    elif mode == "mod":
        conts = list(QUESTS["I"][0])
    elif mode == "pro":
        seed = ["he" if g == "he" else "she"]
        conts = ["was {HI}"]
    elif mode == "pron":
        seed = ["it"]
        conts = ["was {HI}"]
    elif mode == "once":
        seed = ["once"]
        conts = ["there was {HI}"]
    elif mode == "opn":
        if w == "once":
            seed = ["once"]
            conts = ["there was {HI}"]
        elif w == "there":
            seed = ["there"]
            conts = ["was {HI}", "lived {HI}"]
        elif w in ("long", "ago"):
            seed = ["long", "ago"]
            conts = ["there lived {HI}"]
        elif w == "one":
            seed = ["one", "day"]
            conts = ["{HI} woke up"]
        elif w in ("then", "later", "soon", "suddenly", "finally"):
            seed = [w]
            conts = ["{HI} appeared"]
        elif w in ("today", "yesterday", "tomorrow"):
            seed = [w]
            conts = ["{HI} woke up"]
        else:
            seed = ["once"]
            conts = ["there was {HI}"]
    elif mode == "det":
        if w in ("a", "an"):
            seed = ["a", HNO]
            conts = ["named {N} lived {AT}"]
        else:
            seed = ["the", HNO]
            conts = ["was named {N}"]
    elif mode == "prp":
        seed = [PP.get(SET, "in"), "the", SET]
        conts = ["lived {HI}"]
    elif mode == "vrb":
        conts = ["{HI} " + VPAST[w]]
    elif mode == "adv":
        seed = [w]
        conts = ["{HI} appeared"]
    elif mode == "multi":
        seed = ws
        p0 = 0
    if mode == "mod":
        p0 = 1
    QUESTS["I"] = ((("{HI} lived there.",) if mode == "loc" else QUESTS["I"][0]), QUESTS["I"][1])
    QS = p0
    txt = ""
    setx()
    for i in range(len(seed)):
        feed(seed[i], i == 0, False)
    shown = 0
    off = 0
    ctx = [x.lower() for x in seed]
    cand = []
    chw = ""
    wb = True
    sph = [0] * 22
    tend = _ms()
    gen = False
    fq = []
    plan(conts)
    go(3)
    gc.collect()


def proceed():
    global wb, sph, gen, fq, cand, chw, tend
    vs = pickstep()
    cand = []
    chw = ""
    wb = True
    sph = [0] * 22
    tend = _ms()
    gen = False
    fq = []
    plan(vs)


def stepgen():
    global gen, txt, tk, chw, cand
    if not fq:
        gen = False
        return
    w = fq.pop(0)
    p = fpq.pop(0)
    cand = fcq.pop(0)
    chw = w
    tk += 1
    sph.append(min(7, p * 7 // 100 + 1))
    del sph[0]
    if w == ".":
        txt += "."
        setx()
        gen = False
        return
    feed(w, txt == "" or txt[-1] == ".")
    ctx.append(w.lower())
    if len(ctx) > 14:
        del ctx[0]


def finish():
    global shown
    while thk:
        think()
    shown = total
    while gen:
        stepgen()
        shown = total
    shown = total


BTN = (thumby.buttonU, thumby.buttonD, thumby.buttonL, thumby.buttonR)
hold = [0, 0, 0, 0]


def step(i):
    if BTN[i].pressed():
        hold[i] += 1
        return hold[i] == 1 or (hold[i] > 8 and hold[i] % 3 == 0)
    hold[i] = 0
    return False


thumby.display.setFPS(30)
gc.collect()

while True:
    thumby.display.fill(0)
    tick += 1
    u = step(0)
    d = step(1)
    l = step(2)
    r = step(3)
    a = thumby.buttonA.justPressed()
    b = thumby.buttonB.justPressed()

    if scr == 0:
        for sr in STARS:
            if tick % (4 - sr[2]) == 0:
                sr[0] -= 1
                if sr[0] < 0:
                    sr[0] = 71
                    sr[1] = random.randint(0, 30)
            sx_ = sr[0]
            sy_ = sr[1]
            if sy_ < 31 and not (14 <= sx_ <= 58 and sy_ >= 22) and not (20 <= sx_ <= 52 and sy_ <= 22):
                thumby.display.setPixel(sx_, sy_, 1)
        for bx, by, dx, dy in ((0, 0, 1, 1), (71, 0, -1, 1), (0, 39, 1, -1), (71, 39, -1, -1)):
            thumby.display.drawLine(bx, by, bx + dx * 3, by, 1)
            thumby.display.drawLine(bx, by, bx, by + dy * 3, 1)
        rp = (tick % 40) // 5
        if 0 < rp <= 4:
            thumby.display.drawRectangle(22 - rp * 2, 4 - rp, 28 + rp * 4, 15 + rp * 2, 1)
        thumby.display.drawFilledRectangle(22, 4, 28, 15, 1)
        for cx_, cy_ in ((22, 4), (49, 4), (22, 18), (49, 18)):
            thumby.display.setPixel(cx_, cy_, 0)
        for yy, ww in ((19, 5), (20, 3), (21, 1)):
            thumby.display.drawLine(26, yy, 26 + ww - 1, yy, 1)
        for i in range(3):
            oy = (0, -1, -2, -1, 0, 0, 0, 0)[(tick // 3 + i * 2) % 8]
            thumby.display.drawFilledRectangle(30 + i * 6, 10 + oy, 2, 2, 0)
        t = "TinyLLM"[:max(0, (tick - 10) // 3)]
        if (tick // 6) % 2 or len(t) < 7:
            t += "_"
        thumby.display.drawText(t, 15, 25, 1)
        if tick > 40:
            if (tick // 30) % 2:
                thumby.display.drawText("%dK PARAMS" % (min(PAR, tick * PAR // 90) // 1000), 6, 33, 1)
            else:
                thumby.display.drawText("PRESS A", 15, 33, 1)
        if a or b:
            go(1)

    elif scr == 1:
        if u:
            msel = 0
        if d:
            msel = 1
        if a:
            if msel == 0:
                text = ""
                kr = 0
                kc = 0
                go(2)
            else:
                begin("")
        if scr == 1:
            thumby.display.drawFilledRectangle(0, 0, 72, 8, 1)
            thumby.display.drawText("TinyLLM", 1, 1, 0)
            for i in range(3):
                oy = (0, -1, -1, 0)[(tick // 4 + i) % 4]
                thumby.display.drawFilledRectangle(56 + i * 5, 4 + oy, 2, 2, 0)
            names = ("TYPE WORD", "RANDOM")
            for i in range(2):
                y = 13 + i * 14
                nx = 36 - len(names[i]) * 3
                if i == msel:
                    thumby.display.drawFilledRectangle(6, y, 60, 12, 1)
                    for cx_, cy_ in ((6, y), (65, y), (6, y + 11), (65, y + 11)):
                        thumby.display.setPixel(cx_, cy_, 0)
                    thumby.display.drawText(names[i], nx, y + 3, 0)
                else:
                    thumby.display.drawRectangle(6, y, 60, 12, 1)
                    thumby.display.drawText(names[i], nx, y + 3, 1)

    elif scr == 2:
        nc = len(ROWS[kr]) if kr < 3 else 3
        if l or r:
            kc = (kc + (1 if r else -1)) % nc
        if u or d:
            nr = (kr + (1 if d else -1)) % 4
            if kr < 3 and nr == 3:
                x = 1 + kc * 7 + 3
                kc = 2
                for i in range(3):
                    if x < CX[i] + CW[i]:
                        kc = i
                        break
            elif kr == 3 and nr < 3:
                kc = (CX[kc] + CW[kc] // 2) // 7
            kr = nr
            if kr < 3:
                kc = min(kc, len(ROWS[kr]) - 1)
        if a:
            if kr < 3:
                if len(text) < MAXLEN:
                    text += ROWS[kr][kc]
            elif kc == 0:
                if len(text) < MAXLEN:
                    text += " "
            elif kc == 1:
                text = text[:-1]
            else:
                begin(text.strip())
        if b:
            if text:
                text = text[:-1]
            else:
                go(1)
        if scr == 2:
            thumby.display.drawText(">", 1, 1, 1)
            cu = "_" if (tick // 8) % 2 else " "
            thumby.display.drawText(text[-9:] + cu, 8, 1, 1)
            thumby.display.drawLine(0, 9, 71, 9, 1)
            for row in range(3):
                y = 10 + row * 8
                rw = ROWS[row]
                for c in range(len(rw)):
                    x = 1 + c * 7
                    if row == kr and c == kc:
                        thumby.display.drawFilledRectangle(x, y - 1, 7, 8, 1)
                        thumby.display.drawText(rw[c], x + 1, y, 0)
                    else:
                        thumby.display.drawText(rw[c], x + 1, y, 1)
            for i in range(3):
                s = CMD[i]
                x = CX[i] + (CW[i] - len(s) * 6) // 2
                if kr == 3 and kc == i:
                    thumby.display.drawFilledRectangle(CX[i], 32, CW[i], 8, 1)
                    thumby.display.drawText(s, x, 33, 0)
                else:
                    thumby.display.drawText(s, x, 33, 1)
            tw = text.lower().split()
            thumby.display.drawRectangle(50, 32, 22, 8, 1)
            thumby.display.drawText(kind(tw[-1]) if tw else "-", 52, 33, 1)

    else:
        busy = shown < total or gen or thk
        if a and busy:
            finish()
        elif a:
            proceed()
        elif busy:
            if thk:
                think()
            if shown < total:
                shown += 1
            elif gen:
                stepgen()
            off = 0
        else:
            if u and off < len(L) - 3:
                off += 1
            if d and off > 0:
                off -= 1
        nb = shown < total or gen or thk
        if wb and not nb:
            tend = _ms()
        wb = nb
        if b:
            gen = False
            thk = False
            go(1)
        if scr == 3:
            src = L
            if shown < total:
                rem = shown
                src = []
                for s in L:
                    if rem <= 0:
                        break
                    src.append(s[:rem])
                    rem -= len(s) + 1
            end = len(src) - off
            view = src[max(0, end - 3):end]
            nv = len(view)
            for i in range(nv):
                y = 8 + (3 - nv + i) * 8
                thumby.display.drawLine(0, y, 0, y + 7, 1)
                thumby.display.drawText(view[i], 3, y + 1, 1)
            if off == 0 and nv and (tick // (3 if nb else 10)) % 2:
                x = 3 + len(view[-1]) * 6
                if x <= 67:
                    thumby.display.drawFilledRectangle(x, 25, 5, 7, 1)
            if off < len(src) - 3:
                thumby.display.setPixel(70, 9, 1)
                thumby.display.setPixel(69, 10, 1)
                thumby.display.setPixel(71, 10, 1)
            if off > 0:
                thumby.display.setPixel(69, 29, 1)
                thumby.display.setPixel(71, 29, 1)
                thumby.display.setPixel(70, 30, 1)
            if thk:
                thumby.display.drawText("THINK", 0, 32, 1)
                for i in range(8):
                    if i < jn:
                        thumby.display.drawFilledRectangle(34 + i * 5, 33, 3, 6, 1)
                    elif i == jn and (tick // 3) % 2:
                        thumby.display.drawRectangle(34 + i * 5, 33, 3, 6, 1)
            elif nb:
                for i in range(len(cand)):
                    wd = cand[i][0]
                    bl = max(1, cand[i][1] * 22 // 100)
                    x = i * 24
                    sel = wd == chw
                    if wd == ".":
                        wd = "END"
                    if sel:
                        thumby.display.drawFilledRectangle(x, 32, 23, 8, 1)
                    thumby.display.drawText(wd[:4], x, 32, 0 if sel else 1)
                    thumby.display.drawLine(x, 39, x + bl - 1, 39, 0 if sel else 1)
            else:
                ph = (tick // 40) % 3
                if ph == 0:
                    thumby.display.drawFilledRectangle(18, 32, 8, 8, 1)
                    thumby.display.drawText("A", 20, 33, 0)
                    thumby.display.drawText("MORE", 29, 33, 1)
                elif ph == 1:
                    thumby.display.drawFilledRectangle(18, 32, 8, 8, 1)
                    thumby.display.drawText("B", 20, 33, 0)
                    thumby.display.drawText("MENU", 29, 33, 1)
                else:
                    mem = (HN + ("+" + FN if FHAS else ""))[:11]
                    thumby.display.drawText(mem, (72 - len(mem) * 6) // 2, 33, 1)
            ms = (_ms() if nb else tend) - ts
            if ms < 1:
                ms = 1
            t10 = (tk - tk0) * 10000 // ms
            thumby.display.drawFilledRectangle(0, 0, 72, 8, 1)
            thumby.display.drawText("%d.%dt/s" % (t10 // 10, t10 % 10), 1, 1, 0)
            for i in range(22):
                h = sph[i]
                if h:
                    thumby.display.drawLine(50 + i, 8 - h, 50 + i, 7, 0)

    if wp < 72:
        thumby.display.drawFilledRectangle(wp, 0, 72 - wp, 40, 0)
        thumby.display.drawLine(wp, 0, wp, 39, 1)
        wp += 9

    thumby.display.update()
