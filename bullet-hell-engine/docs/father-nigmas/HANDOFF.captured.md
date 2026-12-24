# Handoff: the Belize fight demo

This page is everything needed to understand, rebuild and change the looping "Father Nigmas" video. Written 23 December 2026.

## what it is

A 3 minute video that loops. On the left, the game plays the boss fight by itself: **FATHER NIGMAS** (the boss) against
**ANTHR wGE Kuk** (the player), on a Belize beach at christmas. On the right, a panel says what music is playing: style, section, tune,
bar, key, chords and what comes next. The only sound is the fight music. No sound effects.

The video: out/clips/father-nigmas-loop.webm(1280 x720,30 frames a second,,180 seconds).
Two folders matter. The **game folder** is/home/me/Uploads/primordial-paradox. Inside it, the **engine folder**is
/home/me/Uploads/primordial-paradox/bullet-hell-engine. A short path on this page, such as out/clips/..., is inside the engine folder.
The music is 90 bars of 2 seconds (120 beats a minute, 4 beats a bar). It changes style at section lines, and loops without a seam.
The fight is ten attacks. The player only dodges: the small heart is what can be hit.

## Rights and care

**"Christmas Breeze" is by Gordon Solomon and is not in the public domain.** Ask Gordon Solomon before the game or any clip with it
is shared or published. Its verse and chorus are both in this video.
The owner has approved the fight, its lines, its names and the panel. Change them only when the owner asks.

## Contents
Running order and attacks
2. Music chapters
3. Notes and chords, all 90 bars
4. The engine files, one line each
5. Rebuild the video
6. Picking the work up

# 1. Running order and attacks

## Running order at a glance

Time Music (style, part)IAttacks on screen
0:00 to 0:08 steel band, plain NEsI Welcome Drink (going on)
0:08 to 0:16 VRC7 Welcome Drink (going on); Sorrel Flambe (from 0:11)
0:16 to 0:32 VRC6 Sorrel Flambe (going on); Know Your Customer (from 0:26)
0:32 to 0:48 MMC5 iKnow Your Customer (going on): Shell Company (from:39)
0:48 to 0:56 Sunsoft 5B|Shell Company (going on); Tax Neutral (from e:49)
0:56 to 1:04 Mega Drive i Tax Neutral (going on); Mum's Extra Shift (from l: o1)
1:04 to 1:20 Castlevania manner IMum's Extra Shift (going on); Visiting Hours (from 1:13)|
1:20 to 1:24 steel band, the added verse I Visiting Hours (going on)!
1:24 to 1:32 FDS Visiting Hours (going on); Blue Iguanas (from 1:26)|
1:32 to 1:40 N163 I Blue Iguanas (going on); Postcards From Hell (from i:38)/
1:40 1:56 Final Fantasy 6manner Postcards From Hell(going on); Go slow(from 1:50)
to
1:56 to 2:04 N64, the solo IGo slow (going on); Welcome Drink (again) (from 2:03)
2:04 2:20 Mega Man manner IWelcome Drink (again)(going on); Sorrel Flambe (again)(from 2:15)I
to
2:20 to 2:28 Mega Drive again I Sorrel Flambe(again) (going on)
2:28 to 2:44 SNES / Sor rei Flambe (again)(going on); Know Your Customer(again)(from 2:29); Shell Company (again) (from 2:42)|
2:44 to 2:52 N64, choir and brass i Shell Company (again)(going on)l
2:52 to 3:00 steel band, home I Shell Company(again)(going on); Tax Neutral (again, cut off by the end)(from 2:53)

## Running order by time

This is the video father-nigmas-loop.webm,180 s long.

How it was matched: one frame per second of the whole video, plus 5 frames per second around each change. Each attack shows its name over the box as it starts. The spoken lines in the text box and the shapes on screen agree with that name.

Start IEnd Attack Lines spoken, in order
0:00 0:11 Welcome Drink "HAFA ADAI!SIT. EAT." "I GET STUCK IN CHIMNEYS."/"NO?TOO BAD. MORE CAKE." "GUAM CAN CLI MBA POLE." "TIP YOUR DANCERS!"
0:11 0:25 Sorrel Flambe "SORREL. MY VINTAGE." / "A LIGHT? I INSIST."/"DO STAY FOR DESSERT."/ "ONE SEAT LEFT."
0:26 0:38 KnOW YoUr Cust Omer I ANTHR WGE KUK:"SOURCE OF FUNDS, SANTA?"/ "GIFTS. ALL GIFTS."/ ANTHR WGE KUK:"AND THE REINDEER? WHOSE?"/ "MY COUSIN IN GUAM'S."
0:39 0:49 Shell Company I "A SHELL. IN A SHELL." / "IN A SHELL. IN A SHELL."
0:49 1:01 Tax Neutral I"NOT A HAVEN."/"TAX NEUTRAL."/"ONE ADDRESS. MANY FRIENDS."
1:01 1:13 Mum's Extra Shift "SHE WAS DUE AT NORTHWARD."/"THE WIND CHANGED."/"DINNER IS IN THE OVEN."
1:13 1:26 Visiting Hours "JOHN GRAY?CLIFTON HUNTER?"/"SHE KNOWS YOUR COUSIN." "VISITING IS OVER."
1:26 1:38 Blue Iguanas "THE TURTLES ARE OFF DUTY."/"THEY ARE BLUE. LEAVE IT."
1:38 1:50 Postcards From HellI "GREETINGS FROM HELL." / "GUAM SENT SPAM. LOVELY."
10 1:50 2:03 Go Slow I "ISLAND TIME. GO SLOW."."THE NEIGHBOURS ARE AWAKE."/"NEXT SLEIGH STOP: GUAM!"
11 2:03 2:15 Welcome Drink (again) same five lines as row 1
12 2:15 2:29 Sorrel Flambe (again) Is ame four lines as row 2
13 2:29 2:42 Know Your Customer (again) same four lines as row 31
14 2:42 2:53 Shell Company (again) I same two lines as row 4
15 2:53 3:00 Tax Neutral (again, cut off by the end) I"NOT A HAVEN."/"TAX NEUTRAL."

All ten attacks appear. The first five show twice.
A menu flashes for about 0.2 s between attacks.
The order is not the order of a real fight. The page box "skip the menus: every attack in turn" is ticked by default. So attacks run one after another, your Hp is refilled, and his HP stays 60/60.
HP reads 20/20 in the sampled frames.

## Every attack

### How to read this

**Time** is in seconds after the attack's box opens. In the video, add it to the start time above.
**Places** are the middle of your heart, written (x, y). × goes. right, y goes **down**: The box is × 48 to 208, y 70 to 170. You start at the middle, (128, 120).
**"Go to (x, y)"** means: at that time, hold the arrows toward it, stop there, and wait for the next step.
**The range after a time** is when that move may start, if your other moves are on time.
**Aimed** things hang still, show a dotted line at you, then fly along that line. Step off the line.
**Faint** things (an outline only) cannot hit yet.
**when** uses the real fight's rules. The fight opens with Welcome Drink. when your hit takes him down to a new HP mark (he has 60), that mark's attack comes next. Otherwise one is picked at random from the ones reached so far. A TALK
choice swaps that pool for its own list.

### How the dodges were checked

I replayed every stored proof for this fight in proofs/dodges.json at normal speed., All of them clear. with no hit.
The steps below are **my own simpler moves**, not the stored proofs. I ran each attack on the engine ('bhe') with these moves at normal speed: **o hits**, They never use Z.
They are not checked at the faster speeds (MERCY 34 percent and up)
Be exact. In some attacks, a spot that is 4 px off costs a hit.

### 1. Welcome Drink(m4_bz_welcome)

**when:** opens the fight.
**Length:**throws for 9.7 s. Box open about 11.4 s.
**Way of playing:** free.
**Lines:**0.3"HAFA ADAI!SIT. EAT."2.4"I GET STUCK IN CHIMNEYS."4.4"NO?TOO BAD. MORE CAKE."6.2"GUAM CAN CLIMB A POLE."8."TIP YOUR DANCERS!"
**what comes**

**Rows of rum popo cups** fall from the top. Each row has a hole. Cups use 7 columns: = 60, 83, 105, 128, 150, 173, 196. A row shows faint, then falls 0.6 s later.

Row shows Hole at x I Row is at middle height aboutI

0.5 128 1.6
1.5 83 2.5
2.4 173 3.4
3.3 105 4.4
8.0 150 8.9
8.6 83 and 105 /9.5
9.1 150 and 173 | 10.1
9.7 83 and 105 / 10.6|

**Cake slices, aimed.** They show at 0.9, 1.9, 2.8, 3.7, then 4.7, 5.2, 5.6, 6.1, 6.6, 7.0. Each flies 0.9 s after it shows. At the floor it stops and bursts into two cups that hop up.
**Candy cane.** At 5.9 s he jumps to the left side, level with you. The crook shoots across at that height from 6.9 to 7.3 s.

**Dodge.** Follow the holes. Keep moving so the cakes aim where you no longer are. Change height so the cane misses.

At once, go up to (128, 96)
2 1.8 s (1.5 to 2.2): go to (112, 120).
3 2..8 (2.6 to 3.0): go to (163, 120).
(3.6 to 4.2): go to (128, 150).
14.0 to 5. 5): go to (128, 120): This is the height the cane will take.
5 4 to 5.8): go back up to (128, 96), off the cane's line.
(6.4 to 6.6): go to (92, 120).
8 (7.0 to 8.0): go to (146, 120).
(7.6 to 9.4): go to (163, 120)and stay.

### 2. Sorrel Flambe (m4_bz_sorrel)

**when:**he is at 53HP or less. Also in the first TALK choice's list.
**Length:** throws for 13.3 s. Box open about 14 s.
**way of playing:** free.
**LineS:** 0.3"SORREL. MY VINTAGE."2.8"A LIGHT? I INSIST."7.7"DO STAY FOR DESSERT."12.5"ONE SEAT LEFT."

The floor is 15 squares. Columns 1 to 5 (left to right) have middles x = 66, 97, 128, 159, 190. Rows top, middle, bottom have middles y = 89, 120, 151. You start on column 3, middle.

**what comes**

0.6 to 2.7 s: red drink fills the squares one by one. Dark red squares are wet. They do not hurt.
3.5 s: he strikes a match.
**Aimed red splashes** fly at 1.8, 2.4, 3.0, 3.6, 6.1, 8.6, 11.1 s.
**Fire.** only burning squares hurt:

Seconds I what burns

4 to 4.8 columns 1 and 5
to 5..5 columns 2 and 4
6..3 column 3
6. t0.3 column 3
column3
columns 2 and 4
8.8 columns 1 and 5
9.4 9.9 bottom row
10.0 to 10 middle row
10.7 to 11.1 top row
11.7 to 12.2 chess squares: top 1, 3, 5; middle 2,4; bottom1, 3,5
12.5 to 12.9 the other chess squares: top 2,,4; mid die1,3, 5; bottom 2, 4
13.5 to 14.0 Ievery square except column 4, middleI

**Dodge.** Live in columns 3 and 4. Move just before the fire does.

Stay at the start, column 3 middle (128,120).
2 1.7 s (1.1 to 2.2): column 4 middle (159, 120).
3. 3.0 s (2.8 to 3.2): column 3 bottom (128, 151).
4. 5.5 S (5.4 to 5.6): column 4 bottom (159, 151). Column 3 is about to burn.
5. 7.3 s (7.2 to 7.4): column3bottom(128,151). Column4is about to burn.
6. 8.2 s (7.9to 8.5): column 4top (159,89). The bottom row is next.
10.45s(10.4 to 10.5): column4bottom(159,151)
8. 12.2 s (12.1 to 12.3): column4middle(159,120). stay. It is the one safe seat.
### 3. Know Your Customer(m4_bz_kyc)

**when:** he is at 48 HP or less. Also in the first TALK choice's list.
**Length:** throws for 11.7 s. Box open about 12.7 s.
**way of playing:** shield. Your heart is stuck in the middle. An arrow turns the shield to that side, and it stays there.
**LineS:** 0.3 ANTHR WGE KUK:"SOURCE OF FUNDS, SANTA?"1.9"GIFTS. ALL GIFTS."6.9 ANTHR WGE KUK:"AND THE REINDEER? WHOSE?"9.2"MY COUSIN IN GUAM'S."

**what comes.** Red ID stamps and papers, one side at a time. Each shows faint at the edge, then flies at the middle. Times below are when each reaches the shield (L left, R right, U up, D down):

Stamps: 1.7,1 R 2.0, U 2.5
Papers: R 3.1, R 3.5, L 4.1, D 4.4, U 4.8
Stamps: L 5.5, U 5.8, R 6.0, U 6.4, L 6.8
Papers, faster: D 7.4, D 7.7, R 8.0, R 8.3, L 8.7, U 9.0, U 9.3
Then the candy cane pokes in from the left (about 10.5 s) and from the right (about 11.8 s). It passes **above** your heart. It cannot hit.

**Dodge.** Face each thing as it comes. Only left and right ones can hit: the up and down ones pass just beside the heart (checked on the engine). So seven presses are enough:

0.5 (0.3 to 1.6): press Left.
1.8 (1.7 to 2.1): press Right.
3. 3.8 (3.6 to 4.2): press Left.
4 5 (5.5 to 6.1): press Right.
6 (6.0 to 6.9): press Left.
6 7.4 (6.9 to 8.0): press Right.
8.5 (8.3 to 8.8): press Left. Done.

### 4. Shell Company ('m4_bz_shell')

**when:** he is at 42 HP or less. Also in the first TALK choice's list.
**Length:** throws for 9.7 s. Box open about 12.1 s.
**way of playing:** free.
**LineS:**0.3"AS HELL. IN AS HELL."7.2"IN AS HELL. IN AS HELL.
**what comes**

**Big shells that burst.** Each shows at the top, sinks to its spot, stops, then throws small shells three times, 0.5 s apart: 4 straight (up, down, left, right), then 4 diagonal, then 5 more, and it is gone. Each later shell tilts its
pattern a bit.

Stops at (x, y)IBursts at (s)

(84, 104) 2.1,2.6,3.11
(172, 124) 3.8, 4.3, 4.8
(120, 96) 4.8,5.3, 5.8
(72,132) 16.8, 7.3, 7.8
(184,106)17.8,8.3,8.8
(92,140) 1 9.8, 10.3, 10.81
(164,100) [9.9,10.4,10.9|

**Aimed big shells** fly at 2.6, 4.1, 5.6, 7.0 5.

**Dodge.** Stay low and slide between the small shells.

At once, god own to(128,158)
2.7 s (1.9 to 3.5): go to (96, 158).
3. 4.3 s (3.8 to 4.8): go to (64, 158).
4. 5.2 s (4.9 to 5.6): go to (96, 158):
5. 6.7 s (6.3 to 7.1): go to (128, 158).
6. 10.5 s (10.4 to 10.6): go up to (128, 130)and stay.

### 5. Tax Neutral (m4_bz_neutral)

**when:** he is at 37 HP or less. Also in the first TALK choice's list.
**Length:** throws for 10 s. Box open about 11.5 s.
**Way of playing:** free.
**Lines:** 0.3"NOT A HAVEN."2.7"TAX NEUTRAL." 7.3"ONE ADDRESS. MANY FRIENDS."
**what comes**

**A little building drops in at the top.** Its door shoots a downward fan. At 1.2 s, 5 papers from x 128. At 2.2 s, 4 coins from x 76. At 3.2 s, 5 clipboards from x 180. At 4.2 s, 4 papers from x 104.
**Aimed coins** fly at 2.4, 3.4, 4.4, 5.4 s.
**Coin drip:**9 coins fali one by one, starting between 5.5 and 7.3 s, at x 64, 96,128,160,192,80,144, 112,176.
**Candy cane** from the right. At 6.9 s he jumps level with you. The crook comes at 7.9 to 8.3 s.
**The building again:** 8.5 s, 4 papers from x 92. 9.1 s, 4 coins from x 164. 9.7 s, 7 clipboards from x 128.

**Dodge.** stay low and to the right of the fans. Leave the cane's height.

At once, go to (192, 158)
3.2 s (3.0 to 3.5): go to (128, 158).
3. 4.6s (4.4 to 4.8): go to (192, 158).
you.
4. 6.8 (6.7 to 7.0): go up to (160,,130). The cane locks on your old height and passes under you.
5. 8.9 s (8.6 to 9.2): go to (64, 105) and stay.
### 6. Mum's Extra Shift ('m4 bz shift')

**when:** he is at 30 HP or less. Also in the second TALK choice's list.
**Length:** throws for 10.7 s. Box open about 13.1 s.
**way of playing:** three lines. Top y 95, middle y 120, bottom y 145. Left and right slide. Up and down hop one line. You start on the middle line.
**Lines:** 0.3"SHE WAS DUE AT NORTHWARD." 3.0"THE WIND CHANGED."8.0"DINNER IS IN THE OVEN.

**what comes.** A boat picture drifts in at the top right. It cannot hurt. Things run along the lines. Times are when they reach the middle of the box (x 128):

What From ILineand time(s)1
---I---1---1
Keys/right| middle 2.1,2.4, 2.7. Top3.2,3.5,3.7. Middle 4.3. Bottom 4.5. Top 4.8. Middle 5.1. Bottom 5.3
clipboards/ left / middle 5.7. 6.0. Middle and bottom 6.3.. Top 6.7, 7.0. Top and middle 7.2. Bottom 7.7, 8.0. Middle 8.2, 8.5. Top 8.71
Sea splashes, in threes 1 right I bottom 8.9. Top 9.3. Middle 9.7 1
Keys and clipboards, two sides in turn I left, right I top and bottom 10.5. Middle 10.9. Top and middle 11.3. Bottom 11.7. Middle and bottom 12.1

**Dodge.** Never press Left or Right. Only hop. Each step is **one** press. This one is tight: some moves have only 0.1 s of room.

Time (s) Room Press You are now on

15 0.3 to 2.0 Down bottom
40 4..35 to 4.45 Up middle
93 4. 90 to 5.00 Up top
50 85 70 Down middle
6.50 6.35 to 6.70 Down middle
75 20 Down bottom
5 6.75 6.35 to 7.20 Down bottom
50 70 Up middle
6 7.50 7.35 to 7.70 Up middle
13 10 8.20 Down bottom
10
to
8. 72 8.60 to 8.85 Up I middle I
9 9.37 15 to 9.60 Down bottom
15 0
10 10.15 9.90 to 10.45 Up middle
11 10.70 10.55 10.85 Down bottom
to
12 11.50 11.35 to 11.65 Up middle
13 11.70 11.35 to 12.05 Up I top

By hand, Z helps here: a flash makes you untouchable for 1.2 s (from the code; these steps do not use it)

### 7. Visiting Hours(m4_bz_visiting)

**when:** he is at 24 HP or less. Also in the second TALK choice's list.
**Length:** throws for 10.3 s. Box open about 12.7 s.
**way of playing:** free.
**Lines:** 0.3 "JOHN GRAY? CLIFTON HUNTER?" 3.1 "SHE KNOWS YOUR COUSIN." 10.5 "VISITING IS OVER."

**what comes**

**Bunches of 4 keys** swing in arcs from the top corners: top left 1.1 s, top right 2.3, left 3.4, right 4.6.
**Aimed clipboards** fly at 2.1, 3.2, 4.4, 5.6 s.
**wobbling keys** fall from 5.8 to 7.0 s, at x 72, 184, 128, 96, 160 in that order.
**Candy cane** from the right. At 6.7 s he jumps ievel with you. The crook comes at 7.8 to 8.1 s. From the right it stops short: left of x 78 is out of its reach.
**Last burst:** key bunches from the right 9.1, left 9.8, right 10.4. ciipboards from top middle at 9.7, 10.4, 11.0.

**Dodge.** Stay on the floor and swap sides.

At once, goto(192,158)
2 2.3 s (2.0 to 2.5): go to (64, 158),
.9 (3.6 to 4.1): go to (160, 158).
3. 3
(4.7 to 5.5): go to (96, 158).
7.2 (6.9 to 7.6): go to (64, 158). Same height, but past the cane's reach.
6. 9.7 s (9.6 to 9.9): go to (160, 158).
10.7 s (10.5 to 10.9): go to (96, 130)and stay.

### 8. Blue Iguanas (m4_bz_iguana)

**when:** he is at 18 HP or less. Also in the second TALK choice's list.
**Length:** throws for 10.3 s. Box open about 12.8 s.
**way of playing:** free.
**LineS:** 0.3"THE TURTLES ARE OFF DUTY."4.4"THEY ARE BLUE. LEAVE IT."

**what comes**

**Turtles** slide straight across. (time they start, height y, from which side): 1.0, 160, right.2.3, 104, left. 3.7, 140, right. 5.1, 88, left. 6.6, 154, right.7.8, 120, left.9.0, 130, right.10.1, 100, left.
**Blue iguanas**, aimed and fast. From the top they, charge at 1.8, 2.3, 2.9, 3.4, 3.8, 4.2, 4.6 s. Then from corners and top middle at 5.4, 5.9, 6.3, 6.7, 7.1 s. Then from the top at 9.1, 9.3, 9.8, 10.0, 10.5 (two at once), 11.1 s.
**His big jump.** At 6.7 s he jumps over the spot where you are. At 7.7 s he sits down just **left** of that spot. His body hurts. At 7.9 s six splashes burst up and out from there.

**Dodge.** Keep moving. when he jumps, go right.

1. At once, goto(192,130)

goto(192,130)
1. At once,
(2.3 to 2.5): 9 go to (128, 158).
2. 2.4 s
3. 4.0 S (3.8 to 4.3):9 go to (96, 130).
4 5 (5.3
to 5.6): go to (96, 105).
(6.3 to 6.9): go to (96, 130).
5 6.6
6. 7.3 s (6.7 to 8.0): run right to (192, 130). He lands behind you.
9.0 s (8.9 to 9.1): go to (128, 158)
10.6 s (10.3 to 11. o): go to (96, 158) and stay.

### 9. Postcards From Hell (m4_bz_hell)

**when:** he is at 12 HP or less. Also in the third TALK choice's list.
**Length:** throws for 10.3 s. Box open about 11.9 s.
**Way of playing:** free.
**LineS:**0.3"GREETINGS FROM HELL."6.9"GUAM SENT SPAM. LOVELY."

**what comes**

**Black rock spikes.** A faint crack shows on the floor for 0.8 s. Then the spike shoots straight up. At the top it bursts into two small shells that fall.
1.3 s: x 64,100,156,192.
2.2 s: x 82, 128,174.
4.0 to 5.3 s: a wave, left to right,, x 56, 80,,104,128,176, 200. The hole is x 152.
5.7 to 7. o s: a wave back, right to left. The hole is x 152 again.
8.0, 8.2, 8.5 s: pairs from both walls inward (x 56 and 200, then 78 and 178, then 1oo and 156). These do not burst. They wait at the top and drop back from about 9. o to 9.6 s.
**Aimed postcards** fly at 2.6, 3.2, 4.8, 6.1, 6.8, 9.1,9.6, 10.0, 10.4, 10.9 s.

**Dodge.** Stay low between the cracks. Go high at the end.

At once, goto(128,158)
At once,
2 1.6 (1.3 to 1.8): goto(96,158)
3. 2.6 (2.1 3.2): go to (128, 158).
to
4 3.9 (3.7 to 4.0): go to (192, 158).
6 (4.4 to 4.8): go to (128, 158).
6.1 (6.0 to 6.3): go to (160, 158).
6 s
8.3 (8.2 to 8.4): go to (64, 158)
8. 9.0 s (8.9 to 9.0): go up to (128, 105).
9. 10.4 s (10.2 to 10.7): go to (96, 105) and stay.

### 10. Go Slow(m4_bz_slow)

**when:** he is at 6 HP or less. Also in the third TALK choice's list.
**Length:** throws for 12.7 s. Box open about 14.2 s.
**Way of playing:** all three, in turn: free, then shield(4.2 s), then three lines(6.8 s), then free again (9.3 s). Before each chan gea banner warns you:"SHIELD!","RAILS!","BREAK FREE!"
**LineS:**0.3"ISLAND TIME. GO SLOW."4.6"THE NEIGHBOURS ARE AWAKE."9.3"NEXT SLEIGH STOP: GUAM!"

**what comes**

**Free part.** Coconuts fall from the top from 1.1 to 3.5 s. One aimed coconut flies at 2.4 s. A **blue hole** opens at (128, 146) from 1.2 to 4.2 s. It pulls you in, and its middle hurts.
**shield part.** Howler monkey heads reach the shield: right 5. o s, up 5.4, left 5.8, left 6.1, down 6.3.
**Lines part.** Turtles reach the middle: top and middle 8.1 s, bottom 8.5, middle and bottom 8.9, top 9.3, top and middle 9.7.
**Free part 2.**
9.4 s: he jumps over you. At 10.4 s he sits down just left of that spot. At 10.6 s small shells burst up.
10.3 to 10.6 s: coconuts start falling at x 64, 92, 164, 192.
1l.1 and 11.5 s: aimed iguanas charge.
10.9 s: he jumps over you again. At 11.9 s he sits. At 12.1 s rum popo cups burst up.
12.0,12.4,12.8 s: aimed postcards.

**Dodqe*

**Dodge**

At once, go up to (128,105).
.3 (2. i to 2.5): go to (96, 105). Keep holding against the hole's pull.
2 2 S
(4.2 to 5. o): shield is on. Press Right.
5.8): press Left. Leave it there. (Up and down howlers pass beside the heart.)
7.1 7.9): you are on rails, middle line. Press Down once, to the bottom line. Do not press Left or Right.
to
8 8.4): press Up twice, to the top line.
9.1 (9. o to 9.2): press Down twice, to the bottom line.
8. 9.8 s (9.2 to 10.5): you are free again. Go to (128, 158).
9.11.5 s(11.2to 11.7): go to (160,158).
10. 12.6 s (12. o to 13.2): go to (192, 158) and stay.

## The rules in one paragraph

The screen is 256 by 240 px and the box inside it is x 48 to 208, y 70 to 170. Your heart is 8 px wide, but only its middle 4 px can be hit, so an ordinary 16 px shot hits when its middle is less than 8 px from yours both across and up or
down (a 32 px fire square: less than 16 px); one hit takes 1 or 2 of your 20 Hp and then you are safe for 0.5 s. You move 120 px a second (2 px each step, 60 steps a second), no faster on a diagonal, and nothing moves for the first 0.2 s of
an attack. His shots run 1.15 times faster once the MERcY meter is 34 percent full and 1.3 times from 67 percent. Controls are the arrows, (wAsD also works on the web page) and Z, the flash (the video's power): when free, tap Z to dash 40 px
the way you hold (or last held), stay untouchable 1.2 s and break nearby shots, or hold Z to aim first and let go; on the lines it does the same along a line, and holding lets you pick the line with Up or Down; behind the shield a tap guards
all sides for about 0.2 s and is ready again at once if it catches a shot; after a free or line flash it refills in 0.75 s. The page box **auto** ("Autopilot: play the proven dodge") alone replays the stored safe path from
proofs/dodges.json without Z; with **zed** ("Autopilot uses the Z power when it counts", which also ticks auto) ticked, as in the video, it does not use that path but tries moves on a copy of the game every 0.2 s, looks about 0.8 s ahead,
avoids hits first, then likes a Z use that visibly does something, then likes room around the heart. The box **hush** ("Mute the music only) silences the music and nothing else.

# 2. Music chapters

Times and bars here are for the music as the video plays it (saved version '536547e').

How to read this:
Times are positions in the music file,'tunes/medley.ogg
Bars here count from 1, like "Bar 1 of go" on the video panel. The code counts from o, so subtract 1.
Counting from o: before bar 40, medley, bar, = song bar, From song bar 40 on, medley bar = song bar + 2 (the added verse).
Paths start at the engine folder, bui let-hell-engine'.
Tempo is 120 quarter notes a minute all the way. One bar lasts 2 seconds.
Public domain notes are what the song file says. "christmas Breeze" is by Gordon Solomon and is **NoT public domain**. Ask him before sharing.
Styles named after a game series copy a manner only. The code says no game tune or sample is used.
"Pulse","triangle", "noise" and "samples" are the voices of the NES chip, called 2A03.

### 1. 0:00 to 0:08, bars 1 to 4: steel band, plain NES
Chip: NES2A03.
Plays: lead =pulse 1 (steel pan). Second = pulse 2 (pan strums). Bass =triangle. Drums - noise (hat, snare, grater), kick on the triangle. Samples =bongos; choir at the very end.
Song part:"Carol of the Bells: the band arrives". Groove: intro.
Tune: Carol of the Bells (Leontovych, public domain). The choir's first words of Christmas Breeze (**not public domain**) lead into bar 5.
Key, tempo: G sharp minor, 120.
Distinctive: the bell figure repeats every three beats against four beat bars.
File: tunes/miss_lady_dramatic.py(song()"), sound by" tunes/hear.py.

### 2.0:08 to 0:16, bars 5 to 8: VRC7
Chip: VRC7 (FM add-on chip) plus 2A03.
Plays: lead = FM 1 (own steel pan patch). Second = none. Bass =FM 3 (synth bass). Choir =sampled voices with FM 4to 6 (flute patch) on the same notes.
Drums: noise hat, triangle kick. Pulse 1 echoes the tune.
Song part: "christmas Breeze (Gordon Solomon): the choir": Groove: sung (kick and hat only).
Tune: Christmas Breeze chorus, Gordon Solomon, **not public domain**.
Key, tempo: G sharp minor,120.
Distinctive: a smail sampled choir sings the words.
File: tunes/expansions.py('vrc()").

### 3.0:16 to 0:32, bars 9 to 16: VRC6
Chip: VRC6 (two pulses and a saw) plus 2 Ao3.
Plays: lead = VRC6 pulse 1 (pan). Second = VRC6 pulse 2. Bass = VRC6 saw.
Drums: noise (hat, snare, grater, crash), kick and toms on the triangle. Samples = bongos, cowbell. 2 Ao3 pulse 1 echoes, pulse 2 chops chords.
Song part:"what Child Is This: steel band". Groove: island.
Tune: what Child Is This (the Greensleeves melody), traditional or public domain.
Key, tempo: G sharp minor,120.
Distinctive: saw bass. The drums come in gently, mostly kick, hat and bongos for four bars. The tune's six in a bar is bent to 3+3+2.
File: tunes/expansions.py(vrc6()").

### 4.0:32 to 0:48, bars 17 to 24: MMC5
Chip: MMC5 (two extra pulses) plus 2A03.
Plays: lead =MMC5 pulse 1 (pan). Second=MMC5 pulse2(strums and answers). Bass =2 Ao3triangle.
Drums: noise, with the kick inside the triangle bass. Samples = bongos, cowbell. 2 Ao3 pulse 1 chops chords, pulse 2 echoes.
Song part: "what Child, the refrain: steel band". Groove: lift.
Tune: what Child Is This, refrain. Traditional or public domain.
Key, tempo: G sharp minor,120.
Distinctive: four pulse voices at once, using the same instrument shapes as the plain NES.
File: tunes/expansions.py(mmc5()).

### 5.0:48too:56, bars 25 to 28: Sunsoft5B
Chip: Sunsoft 5B (three square voices)plus 2 Ao3.
Plays: lead = 5B A (pluck). Second = 5B B. Chords = 5B C (fast arpeggios).
Bass = 2 Ao3 triangle. Drums: noise, kick in the bass. Samples = bongos, cowbell. Pulse 1 echoes.
Song part:"Miss Lady, verse". Groove: island.
Tune: Good Morning Miss Lady, Belizean folk song (traditional). Moved up a half step and made minor.
Key, tempo: G sharp minor, i20.
Distinctive: one voice plays whole chords by running through their notes.
File: tunes/expansions.py(('s5b()).

### 6.0:56 to 1:04, bars 29 to32: Mega Drive
Console: Sega Mega Drive (Genesis). YM2612 FM chip and SN76489 square and noise chip.
Plays: lead = FM 2 (pan). Second = FM 3 (electric, piano strums, brass answers), FM 4 and 5 add chord notes. Bass = FM 1 (slap bass)
Drums: sample chan nei (kick, snare, toms, cowbeli), noise (hat, grater, crash). Square voices add echo and a chord run.
Song part: "Miss Lady, chorus: punta". Groove: punta.
Tune: Miss Lady chorus, traditional. A brass pickup of God Rest Ye leads out.
Key, tempo: G sharp minor,120.
Distinctive: the punta beat and bass line, with slap bass.
File: tunes/genesis_take.py, sound by" consoles/genesis.py

### 7.1:04 to 1:20, bars 33 to 40: Castlevania manner
Chip: plain NES 2A03.
Plays: lead = pulse 1 (brass). Second = pulse 2 (broken chords in sixteenths, some echo). Bass = triangle, eighths jumping octaves.
Drums: noise (snare, crash, and bongos and cowbell imitated), kick in the triangle. No samples.
Song part: "God Rest Ye: soca, in counterpoint". Groove: soca.
Tune: God Rest Ye Merry Gentlemen, traditional or public domain.
Key, tempo: G sharp minor,120.
Distinctive: the song's written second line comes out here as broken chords, not as_a second melody.
File: arranger/house.py('castle()"), fed by arranger/songs. pyandarranger/roles.py.
### 8.1:2oto 1:24, bars 41and 42: steel band, the added verse
Chip: NES 2A03.
Plays: lead = pulse 1 (brass, last note fades out). Second = pulse 2 (soft pan strums). Bass = triangle.
Drums: **only the hi-hat is heard.** The code writes kick and snare too, but the hat overwrites them on the one noise voice. No samples, no choir.
Song part: not in the song. The medley adds, it. Groove: breeze.
Tune: Christmas Breeze **verse**, Gordon Solomon, **not public domain**. Its one beat pickup starts at 1:19.5.
Key, tempo: F minor, 120.
Distinctive: the only place the verse is heard.
File: tunes/breeze_verse.py, notes in tunes/christmas_breeze_verse.tune

### 9.1:24 to 1:32, bars 43 to 46: FDs
Chip: Famicom Disk System wave voice (FDs)plus 2 Ao3.
Plays: lead = FDs (pan wave). Second = 2 Ao3 pulse 1. Bass = triangle. Pulse 2 echoes.
Drums: noise, kick mostly in the bass. Samples = bongos, cowbell; choir pickup at the end.
Song part: "Christmas Breeze (Gordon Solomon): F minor". Groove: breeze.
Tune: Christmas Breeze chorus, **not public domain**.
Key, tempo: F minor, 120. The last chord lifts into G sharp minor.
Distinctive: the chorus turned minor on a drawn wave sound.
File: tunes/expansions.py(fds()).

### 10.1:32to 1:40, bars 47 to 50: N163
Chip: N163 (wave add-on chip) plus 2A03.
Plays: lead = Nl63 voice 1 (pan). Second = none. Bass = voice 3. Choir = sampled voices with voices 4 to 6 on the same notes.
Drums: noise hat, triangle kick. Pulse 1 echoes.
Song part:"christmas Breeze: the choir. G sharp minor". Groove: sung.
Tune: Christmas Breeze chorus, **not public domain**, One low pickup note of what Child leads out.
Key, tempo: G sharp minor,120.
Distinctive: the choir's second visit, three half steps up from the F minor before it.
File: tunes/expansions.py(('n163()").

### 11. 1:40 to 1:56, bars 51 to 58: Final Fantasy 6 manner
Chip: Super Nintendo (SNES) sound chip.
Plays: lead = choir, with strings an octave below. Second = choir or pan replies. Bass = low strings. Chords = strings.
Drums: held back (kick, bongos, snare, hat, grater).
Song part:"what Child: choir and pan". Groove: island.
Tune: what Child Is This, traditional or public domain.
Key, tempo: C sharp minor,120.
Distinctive: orchestral sound. In bars.53, and 57 the renderer, treats the answering pan as the lead and the choir as second.
File: arranger/house_consoles.py(ff6()), sound by consoles/snes.py

### 12.1:56 to 2:04, bars 59 to 62: N64, the solo
Console: Nintendo 64 style, sampled instruments made by the project's code.
Plays: lead = steel pan soio (the song stores it as the "second lane). Second = none. Bass = slap and popped bass.
Drums: drum kit (kick, snare, hats, crash) and hand drums (bongos, cowbell, grater).
Song part: "The pan man's solo". Groove: solo.
Tune: the project's own solo. Not a known melody, says the song file.
Key, tempo: G sharp minor, 120.
Distinctive: the only solo break.
-File: tunes/n64_take.py, sound by consoles/n64. pyandconsoles/n64_bank.py

### 13.2:04to 2:20, bars 63to 70: Mega Man manner
Chip: NES 2 Ao3 with its sample channel.
Plays: lead = pulse 1 (pan, then brass). Second = pulse 2 (second line, chord runs,, echo). Bass = galloping triangle.
Drums: noise(hat, snare, grater, crash). Samples= bongos, cowbell, plus its own kick and snare.
Song parts:"Fugue on Miss Lady"(bars 63 to 66),"Miss Lady, verse: everybody"(67 to 70). Grooves: fugue, then lift.
Tunes: a fugue built on the first bar of Miss Lady (project's own working), then her verse (traditional)
Key, tempo: G sharp minor, 120.
Distinctive: voices enter one after another, then the full band.
File:"tunes/mm_take.py, instruments in consoles/mm.py

### 14. 2:20 to 2:28, bars 71 to 74: Mega Drive again
Console: Mega Drive, same chips as chapter 6.
Plays: lead = FM 2 (brass), doubled by FM 5. FM 4 =, low brass an octave under., Second = FM 3 (strums, brass answers). Bass = FM 1 (slap)
Drums: sample channel (kick, snare, bongos, cowbell), noise (hat, grater, crash).
Song part: "Miss Lady, chorus: everybody", Groove: punta.
Tune: Miss Lady chorus, traditional.
Key, tempo: G sharp minor,120.
Distinctive: much thicker than its first visit, with brass on three voices.
File: tunes/genesis_take.py.

### 15.2:28 to 2:44, bars 75 to 82: SNES
Console: Super Nintendo, eight sample voices with echo.
Plays: lead = distorted guitar, doubled on a second voice. Second = pan. Chords = power chords. Bass = slap bass.
Drums: rock kit plus bongos, cowbell and grater. One orchestra hit at the start.
Song part:"what child, the refrain: everybody". Groove: lift. The choir pickup of Christmas Breeze (**not public domain**) ends it.
Tune: what Child Is This, refrain. Traditionai or public domain.
Key, tempo: G sharp minor,120.
Distinctive: the rock version. The code gives the biggest refrain to the guitars.
File: tunes/snes_take.py, sound by" consoles/snes.py.
### 16.2:44 to 2:52, bars 83 to 86: N64, choir and brass
Console: Nintendo 64 style.
Plays: lead = trumpet, trombone an octave under. Choir = sung word samples over "aah" and "ooh" voices. Bass = slap bass. Strings hold the chords.
Drums: kick and closed hat, timpani. One glockenspiel note marks the start.
Song part:"christmas Breeze: the choir and the brass". Groove: sung.
Tune: Christmas Breeze chorus, **not public domain**
Key, tempo: G sharp minor, 120.
Distinctive: the biggest choir moment, with a timpani roll into the ending.
File: tunes/n64_take.py.

### 17. 2:52 to 3:00, bars 87 to 90: steel band, home
Chip: NES 2A03.
Plays: lead =pulse 1 (pan). Second =pulse2(strums, then a last organ note). Bass=triangle.
Drums: noise(snare, open hat, crash), kick in the bass. Samples=bongos, cowbell. No choir.
Song part:"Home". Groove: soca.
Tune: the last bar of Miss Lady's verse three times (traditional), then a long G sharp.
Key, tempo: G sharp minor, 120. The last chord turns major.
Distinctive: same band as the start, so the loop back to o: oo has no change of style.
File:'tunes/miss_lady_dramatic.py", sound by" tunes/hear.py.

## How the medley is joined

All in tunes/medleypy
Each style renders the whole song, fresh. The medley keeps only that style'sbars, as listed in'soNG_PLAn.
Handover: during, the half second before a new block, the old style fades out and the new one fades in, at equal power: So each new sound starts 0.5 s before the time above.
Loudness: each block is scaled to be as loud as the plain NES band over the same bars (measured with the Bs.1770 loudness filters): The song keeps its own rise and fall.
Verse splice: two bars are added at:20., The verse plays alone there, starting, one beat early. The F minor chorus keeps its own pickup under the end of the verse. The verse is set as loud as that chorus.
Limiter: peaks are held under 0.89 of full scale (-1 dBFs), wrapping round the loop. By the numbers in the code it dips 50 ms each side of a peak (a comment there says 5 ms).
Length: 90 bars, 180 s, stereo, 44.1 kHz, 0gg, Vorbis quality 2. It loops.
Checked: tunes/medley.ogg matches the hash in tunes/medley_record.txt, and the current song and plan match the record too. I did not run a rebuild.
The game plays this file'in the Belize fight ('web/themes/betize.py', 'RECo RDING').

## How to change the music

To change I EditI
Miss Lady notes It unes/miss_lady_verse.tune, "tunes/miss_lady_chorus.tune
Christmas Breeze chorus notes It unes/christmas_breeze.tune(if the number of notes changes, fixwo RDs'in tunes/miss_lady_dramatic.py)
Verse not esI tunes/christmas_breeze_verse.tune(written in Fmaj or; the code makes it minor)
Bells, what Child, God Rest, fugue, solo, ending! tunes/miss_lady_dramatic. Py(BELLs, CHILD TUNE 'REFRAIN_TUNE',"GOD_REST',"SUBJECT', ANSWER', SUBJECT_LOW", SEQUENCE', SOLO',"HER_LAST')!
ChordsIcHoRDs'in tunes/miss_lady_dramatic.py; for the verse, CHORDsin tunes/breeze_verse.py
Drum patterns "GROOVEs'and FILLs"-in tunes/miss_lady_dramatic.py(the verse uses GROo VES["breeze"])
Bass patterns BAss Esintunes/miss_lady_dramatic. pypunta bass isc HORUS_BASs'in tunes/miss_lady.py
Song sections "FORM in tunes/miss_lady_dramatic.py
Style orderI "SONG_PLAN in tunes/medley. Py
How one style sounds I the "File" line of its chapter

Traps:
The cHoRDs and drum lines inside the.tune files do not drive the fight music. Use the Python tables above.
'kEys in the song file does not transpose anything. It only feeds the rule against clashing notes.
That rule can move or cut bass and second line notes that ciash. Your edit there may not sound exactly as written.
tests/test_medley. pyexpects: every block starts on a song section, every style is used, the first and last are2ao3, and sections with the 'sung groove go to 'vrc7',"nl63'or" n64'. It also holds the verse notes, so update it if you
change them.
If you move or resize sections, also check the fixed bar numbers in parts()(song file), tunes/snes_take.py(PLAN'),"tunes/n64_take.py"(top constants and" timpani()"), tunes/genesis_take.py(last bar), and'vERSE_AT"in
"tunes/medley.py

Rebuild, from the engine folder (needs node, ffmpeg, numpy, scipy):


nice -n 10 python3 -m tunes. medley --processes 1


This writes tunes/medley.ogg. After a real change it then stops with "the medley is not the one in medley_record.txt". That is expected. The new file is already written.
Listen to it. If it is right, accept it:


nice -n 10 python3-m tunes. medley--processes 1 --record


Add.-clip'to also make'out/clips/medley.webm', which names each style as it plays.
## Notes and chords, all 90 bars

This is the song as written (the steel band's score): Every style plays these; some add echoes,, arpeggios or extra drums of their own,
and drop a voice where the chip has too few. A note is name@start: length',, counted in sixteenths inside the bar (o to 15;, a bar is 2 s).
'lead, is the tune, second'the answering and strumming voice,"bass the bass.. groove names the drum pattern (table below).
(fading out)and(fading in) mark notes heard only faintlv, on either side of the verse.


### Carol of the Bells: the band arrives

**Bar 1** 0:00 I 2A03 steel band I G# minor I chords: G#m I groove: intro
lead: B4@0:4A#4@4:2B4@6:2G#4@8:4B4@12:4
second: rest
bass: G#1@0:3D#2@6:2G#1@8:3D#2@14:2
**Bar2**o: o22 Ao3steelbandG#minor chords: G#m groove: intro
lead: A#4@0:2B4@2:2G#4@4:4B4@8:4A#4@12:2B4@14:2
second:. rest
bass: D#2@0:3D#2@6:2G#1@8:3D#2@14:2

**Bar 3** 0:04 I2 Ao3 steel band I G# minor I chords: E I groove: intro
lead: G#4@0:4B4@4:4A#4@8:2B4@10:2G#4@12:4
second: E4@2:1 E4@6:1 E4@10:1 E4@14:1
bass: E2@0:3B2@6:2B2@14:2

**Bar 4** 0:06./.2A03 steel band.1 G# minor.1, chords: D#7 (8/16), G#m (8/16) 1 groove: intro (fill bar)
ead: B4@0:4A#4@4:2B4@6:2G#4@8:4G#4@12:2A#4@14:2
second: D#4@2:1D#4@6:1D#4@10:1D#4@14:1
bass: D#2@0:3G2@6:2G#1@8:3D#2@14:2


### Christmas Breeze (Gordon Solomon): the choir

**Bar 5**:8/vRc7/G#minor|chords: G#m1groove: sung
lead: B4@0:3B4@3:1 B4@4:2B4@6:2
second: rest
bass: G#1@0:6D#2@8:6

**Bar6**0:10|VRC7|G#minor1chords: C#m(4/16), G#m(4/16), G#m(4/16), G#m(4/16)groove: sung
lead: C#5@0:1 C#5@1:2C#5@3:1B4@4:2A#4@6:2B4@8:4 G#4@12:2A#4@14:2
second: rest
bass: E2@0:6D#2@8:6

**Bar 7** e:12 VRC7 1 G#minor I chords: G#m groove: sung
lead: B4@0:3B4@3:1B4@4:2B4@6:1
second: rest
bass: G#1@0:6D#2@8:6

**Bar 8** 0:14 / vRc7| G# minor |. chords: D#7.(4/16), D#7(4/16), G#m (4/16), G#m (4/16)I groove: sung (fill bar)
lead: A#4@0:1A#4@1:2A#4@3:1G#4@4:2G4@6:2G#4@8:4G#4@14:2
second: rest
bass: D#2@0:6D#2@8:6


### what Child Is This: steel band

**Barg**:16/vRc6/G#minor Ichords: G#mIgroove: island
lead: B4@0:6C#5@6:2D#5@8:4E5@12:2D#5@14:2
second: D#4@2:1G#4@6:1D#4@10:1G#4@11:1D#4@14:1
bass: G#1@0:2D#2@3:2G#2@6:2G#1@8:2B1@11:2B1@14:2

**Bar 10** 0:18 I VRC6 I G# minor _chords: F#| groove: island
lead: C#5@0:6A#4@6:2F#4@8:4G#4@12:2A#4@14:2
second: C#4@2:1C#4@6:1C#4@10:1F#4@11:1C#4@14:1
bass: F#2@0:2C#3@3:2F#3@6:2F#2@8:2C#3@11:2A#2@142

**Bar 11**e:20 IVRC6 | G# minor I chords: G#m Igroove: island
lead: B4@0:6G#4@6:2G#4@8:4G4@12:2G#4@14:2
second: D#4@2:1D#4@6:1D#4@10:1G#4@11:1D#4@14:1
bass: G#1@0:2D#2@3:2G#2@6:2G#1@8:2D#2@11:2B1@14:2

**Bar 12** 0:22 / VRC6 | G# minor I chords: D# I groove: island (fill bar)
lead: A#4@0:6G4@6:2D#4@8:6G#4@14:2
second: A#4@2:1A#4@3:2G4@6:2D#4@11:1D#4@12:3
bass: D#2@0:2A#2@3:2D#3@6:2D#2@8:2A#2@11:2D#2@14:2

**Bar 13** 0:24 / VRC6 I G# minor chords: G#m groove: island
lead: B4@0:6C#5@6:2D#5@8:4E5@12:2D#5@14:2
second: rest
bass: G#1@0:2D#2@3:2G#2@6:2G#1@8:2B1@11:2B1@14:2

**Bar 14** 0:26 VRC6| G# minor chords: F#I groove: island
lead: C#5@0:6A#4@6:2F#4@8:4G#4@12:2A#4@14:2
second: C#4@2:1C#4@6:1C#4@10:1F#4@11:1C#4@14:1
bass: F#2@0:2C#3@3:2F#3@6:2F#2@8:2C#3@11:2A#2@14:2

**Bar15**:281VRC6/G#minor1chords: G#m(8/16), D#(8/16)| Igroove: island
lead: B4@0:4 A#4@4:2 G#4@6:2 G4@8:4 F4@12:2 G4@14:2
second: D#4@2:1D#4@6:1D#4@10:1G4@11:1D#4@14:1
bass: G#1@0:2D#2@3:2G#2@6:2D#2@8:2A#2@11:2G2@14:2

**Bar 16**e:30. vRc6/G#minor/chords: G#m/groove: island (fill bar)
lead: G#4@0:8G#4@8:8
second: D#4@2:1G#4@3:1D#4@6:1D#5@8:2B4@111G#4@12:1B4@14:2
bas5: G#1@0:2D#2@3:2G#2@6:2


### what Child, the refrain: steel band

**Bar 17**e:32IMMc5 I G# minor_I chords: B I groove: lift
lead: F#5@0:8F#5@8:4F5@12:2D#5@14:2
second: D#4@2:1F#4@3:1D#4@6:1D#4@10:1F#4@11:1D#4@14:1
bass: B1@0:2B1@3:1B2@6:2F#2@8:2B2@11:1 F#2@14:2

**Bar 18** 0:34 I MMC5 | G# minor chords: F#【 groove: lift
lead: C#5@0:6A#4@6:2F#4@8:4G#4@12:2A#4@14:2
second: C#4@2:1F#4@3:1C#4@6:1C#4@10:1F#4@11:1C#4@14:1
bass: F#2@0:2F#2@3:1F#3@6:2C#3@8:2F#3@11:1C#3@12:2C#3@14:2

**Bar 19** 0:36I MMC5 I G# minor_1_chords: G#m I groove: lift
lead: B4@0:6G#4@6:2G#4@8:4G4@12:2G#4@14:2
second: D#4@2:1G#4@3:1D#4@6:1D#4@10:1G#4@111D#4@14:1
bass: G#1@0:2G#1@3:1G#2@6:2D#2@8:2G#2@11:1B1@12:2D#2@14:2

**Bar 20** e:38 IMMC5 | G# minor I chords: D#groove: lift (fill bar)
lead: A#4@0:6G4@6:2D#4@8:8
second: D#4@2:1G4@3:1D#4@6:1D#5@8:2A#4@11:1G4@12:1A#4@14:2
bass: D#2@0:2D#2@3:1D#3@6:2A#2@8:2D#3@11:1G2@12:2A#2@14:2

**Bar 21** 0:40 / MMC5 | G# minor I chords: B groove: lift
lead: F#5@0:8F#5@8:4F5@12:2D#5@14:2
second: D#4@2:1F#4@3:1D#4@6:1D#4@10:1F#4@11:1D#4@14:1
bass: B1@0:2B1@3:1B2@6:2F#2@8:2B2@11:1F#2@14:2

**Bar 22** 0:42/MMC5_/ G# minor./_chords:. F#_I groove: lift
lead: C#5@0:6A#4@6:2F#4@8:4G#4@12:2A#4@14:2
second: C#4@2:1F#4@3:1C#4@6:1C#4@10:1F#4@11:1C#4@14:1
bass: F#2@0:2F#2@3:1F#3@6:2C#3@8:2F#3@11:1C#3@12:2C#3@14:2

**Bar23**:44/MMC5/G#minor1chords: G#m(8/16), D#(8/16)|groove: lift
lead: B4@0:4A#4@4:2G#4@6:2G4@8:4F4@12:2G4@14:2
second: D#4@2:1G#4@3:1D#4@6:1D#4@10:1G4@11:1D#4@14:1
bass: G#1@0:2G#1@3:1 G#2@6:2A#2@8:2D#3@11:1A#2@12:2A#2@14:2

**Bar 24**@:46MMC5|G#minorI chords: G#m |groove: lift (fill bar)
lead: G#4@0:8G#4@8:6G#4@14:2
second: B4@2:1B4@3:2G#4@6:2D#4@11:1G#4@12:3
bass: G#1@0:2G#1@3:1G#2@6:2D#2@8:2G#2@11:1B1@12:2D#2@14:2


### Miss Lady, verse

**Bar25**:48 Sunsoft5BG#minor Ichords: G#mgroove: island
lead: G#4@0:4B4@4:2A#4@6:2G#4@8:3B4@11:3B4@14:2
second: D#4@2:1D#4@6:1D#4@10:1G#4@11:1 D#4@14:1
bass: G#1@0:2D#2@3:2D#2@6:2G#1@8:2D#2@11:2B1@14:2

**Bar 26**e:50/Sunsoft5B1G#minor/chords: G#m(8/16), D#7(8/16)|groove: island
lead: G#4@0:2G#4@2:2F#4@4:2E4@6:2D#4@8:3G4@11:5
second: D#4@2:1G#4@3:1B3@6:1 A#4@10:1D#5@11:1D#5@12:3
bass: G#1@0:2D#2@3:2G#2@6:2D#2@8:2A#2@11:2G2@14:2

**Bar 27** 0:52ISunsoft 5BI G# minor I chords: D#7 Igroove: island
lead: A#4@0:2A#4@2:2C#5@4:2B4@6:2A#4@8:3C#5@11:3C#5@14:2
second: C#4@2:1D#4@6:1C#4@10:1C#4@11:1C#4@14:1
bass: D#2@0:2A#2@3:2D#3@6:2D#2@8:2A#2@11:2A#2@14:2

**Bar28**0:54/Sunsoft5B/G#minor1chords: D#7_(8/16), G#m(8/16)|groove: island(fill bar)
lead: B4@0:2B4@2:2A#4@4:2A#4@6:2G#4@8:3G#4@11:3D#5@14:2
second: D#4@2:1D#4@6:1D#4@10:1G#4@11:1D#4@14:1
bass: D#2@0:2G2@3:2D#3@6:2G#1@8:2D#2@11:2B1@14:2


### Miss Lady, chorus: punta

**Bar29**:56IGe nes is/Mega Drive|G#minor Ichords: G#m groove: punta
lead: D#5@0:4B4@4:2C#5@6:2D#5@8:3B4@11:3C#5@14:2
second: D#4@2:1G#4@6:1D#4@10:1G#4@11:1G#4@14:1
bass: G#2@0:2B2@3:2G#2@6:1G#3@8:2D#3@11:1B2@12:1G#2@14:1

**Bar 30** 0:58/Genesis /Mega Drive G#minor/chords: G#m(8/16), D#7(8/16)|groove: punta
lead: D#5@0:2D#5@2:2E5@4:2D#5@6:2C#5@8:3A#4@11:5
second: B4@2:1B4@3:2G#4@6:2D#4@11:1G4@12:3
bass: G#2@0:2B2@3:2D#3@6:1D#3@7:1A#2@8:2D#3@11:2G3@14:1

**Bar 31** 1:00 | Genesis / Mega Drive | G# minor | chords: D#7 groove: punta
lead: A#4@0:2A#4@2:2C#5@4:2B4@6:2A#4@8:3C#5@11:3C#5@14:2
second: C#4@2:1D#4@6:1C#4@10:1C#4@11:1C#4@14:1
bass: D#2@0:2A#2@3:2G2@6:1D#3@8:2E3@11:1C#3@12:1A#3@14:1

**Bar 32**1:02|Genesis/Mega Drive|_G#minor.1_chords: D#7(8/16), G#m(8/16)|groove: punta(fill bar)
lead: B4@0:2B4@2:2A#4@4:2A#4@6:2G#4@8:3G#4@11:1G#4@12:4
second: D#4@2:1D#4@6:1D#4@10:1G#4@11:1D#4@14:1
bass: D#3@0:2G2@3:1G2@4:1D#2@6:1


### God Rest Ye: soca, in counterpoint

**Bar33**1:04|Castlevania manner1G#minor Ichords: G#m(4/16), G#m(4/16), D#7(4/16), C#m(4/16)/groove: soca
lead: G#4@0:4D#5@4:4D#5@8:4C#5@12:4
second: D#4@0:4B3@4:4A#3@8:4C#4@12:4
bass: G#2@0:4F#2@4:4D#2@8:4E2@12:4

**Bar 34**1:06/CastlevaniamannerG#minor chords: G#m(4/16), D#7(4/16), G#m(4/16), B(4/16)Igroove: soca
lead: B4@0:4A#4@4:4G#4@8:4F#4@12:4
second: D#4@0:4F#4@4:4G#4@8:4A#4@12:4
bass: G#2@0:4A#2@4:4B2@8:4 F#2@12:4

**Bar35**1:08ICastlevaniamanner/G#minor|chords: E(4/16), F#(4/16), B(4/16), C#m(4/16)|groove: soca
lead: G#4@0:4A#4@4:4B4@8:4C#5@12:4
second: G#4@0:4F#4@44D#4@8:4C#4@12:4
bass: E2@0:4D#2@4:4F#2@8:4E2@12:4

**Bar 36**1:10/Castlevania manner G#minor / chords: D#(4/16), D#(4/16), D#(4/16), D#7(4/16)Igroove: soca (fill bar)
lead: D#5@0:12D#5@12:4
second: A#3@0:4B3@4:4A#3@8:4B3@12:4
bass: D#2@0:4F#2@4:4G2@8:4F#2@12:4

**Bar 37** 1:12 | Castlevania manner G#minor「chords: E(4/16), C#m(4/16), B(4/16), E(4/16)【groove: soca
lead: E5@0:4C#5@4:4D#5@8:4E5@12:4
second: G#3@0:4A#3@4:4B3@8:4C#4@12:4
bass: E2@0:4 F#2@4:4 D#2@8:4C#2@12:4

**Bar 38**1:14|Castlevania manner G#minor/chords: F#(4/16), E(4/16). G#m(4/16), C#m(4/16)1 groove: soca
lead: F#5@0:4G#5@4:4D#5@8:4C#5@12:4
second: A#3@0:4G#3@4:4B3@8:4C#4@12:4
bass: F#2@0:4E2@4:4D#2@8:4E2@12:4

**Bar 39**1:16ICastlevania manner|G# minor 1chords: G#m(4/16), E(4/16), F#(4/16), B (4/16)|groove: soca
lead: B4@0:4 G#4@4:4 A#4@8:4 B4@12:4
second: D#4@0:4E4@4:4F#4@8:4E4@12:4
bass: G#2@0:4B2@4:4A#2@8:4G#2@12:4

**Bar 40** 1:18_/ Castlevania manner | G# minor. chords: C#m (8/16), D#7 (8/16)I groove: soca (fill bar)
lead: C#5@0:12F4@12:2(fading out)G#4@12:2G4@14:2G4@14:2(fading out)
second: C#4@0:4 G#4@4:4A#4@8:4A#4@12:4 (fading out)
bass: C#2@0:4E2@4:4C#2@8:4A#1@12:4(fading0ut)


### Christmas Breeze(Gordon Solomon): the verse, Fmi nor

**Bar 41** 1:20 I 2 Ao3 steel band: the verse I F minor I chords: Bbm (half a bar), C (half a bar) I groove: breeze, but only its hi-hat sounds
lead: G4@0:1F4@2:4F4@6:1F4@7:1E4@8:2E4@10:1E4@11:1 Db4@12:2C4@14:1F4@15:17
second: Db4@2:1 Db4@6:1G4@10:1E4@14:1
bass: Bb1@0:2F2@6:2C2@8:2E2@12:2G2@14:2

**Bar 42** 1:22. I 2 Ao3 steel band: the verse I F minor I chords: Fm I groove: breeze, but only its hi-hat sounds
lead: F4@12:2(fading in)G4@14:2 (fading in)
second: F4@2:1F4@6: iAb4@10:1 Bb4@12:4(fading in)F4@14:1
bass: F2@0:2C3@6:2F2@8:2 Bb1@12:4(fading in)Ab2@12:2C3@14:2


### Christmas Breeze (Gordon Solomon): F minor

**Bar 43**1:24FDS I F minor. I chords: FmI groove: breeze
lead: Ab4@0:3 Ab4@3:1 Ab4@4:2 Ab4@6:2
second: F4@2:1F4@6:1F4@10:1 Ab4@11:1F4@14:1
bass: F2@0:3 C3@6:2F2@8:3 Ab2@12:2C3@14:2

**Bar44**1:26/FDs/Fmi nor1. chords: Bbm(4/16), Fm(4/16), Fm(4/16), Fm(4/16)1groove: breeze
lead: Bb4@0:1 Bb4@1:2 Bb4@3:1 Ab4@4:2G4@6:2_Ab4@8:4F4@12:2G4@14:2
second: Db4@2:1C4@6:1F4@10:1 Ab4@11:1 C4@14:1
bass: Bb1@0:3C3@6:2F2@8:3 Ab2@12:2C3@14:2

**Bar 45**1:28 FDS / F minor I chords: Fm I groove: breeze
lead: Ab4@0:3 Ab4@3:1 Ab4@4:2 Ab4@6:1
second: F4@2:1 F4@6:1F4@10:1 Ab4@11:1F4@14:1
bass: F2@0:3C3@6:2F2@8:3 Ab2@12:2C3@14:2

**Bar46**1:30/FDs./Fmi nor/chords:. c. (4/16).. c_(4/16).. Fm(4/16), Eb7(4/16)1groove: breeze(fill bar)
lead: G4@0:1G4@1:2G4@3:1F4@4:2E4@6:2F4@8:4 Ab4@12:2 Bb4@14:2
second: E4@2:1 E4@6:1F4@10:1 Ab4@11:1 Eb4@14:1
bass: C2@0:3G2@6:2F2@8:3 Eb2@12:2 Bb2@14:2
### Christmas Breeze: the choir, G sharp minor

**Bar47**1:32N163/G#minor Ichords: G#mgroove: sung
lead: B4@0:3 B4@3:1B4@4:2 B4@6:2
second: rest
bass: G#1@0:6D#2@8:6

**Bar48**1:34/N163|G#minor chords: C#m(4/16), G#m(4/16), G#m(4/16), G#m(4/16)groove: sung
lead: C#5@0:1C#5@1:2C#5@3:1B4@4:2A#4@6:2B4@8:4G#4@12:2A#4@14:2
second: rest
bass: E2@0:6D#2@8:6

**Bar4g**1:36N163G#minor|chords: G#m/qroove: sung
lead: B4@0:3 B4@3:1 B4@4:2 B4@6:1
second: rest
bass: G#1@0:6D#2@8:6

**Bar 50**1:38/N163| G#minor1chords: D#7(4/16), D#7(4/16), G#m(4/16), G#m (4/16)Igroove: sung(fill bar)
lead: A#4@0:1A#4@1:2A#4@3:1G#4@4:2G4@6:2G#4@8:4C#4@14:2
second: rest
bass: D#2@0:6D#2@8:6


### what Child: choir and pan

**Bar 51**1:40 IFi nal Fantasy 6 manner I C# minor I chords: C#m | groove: island
lead: E4@0:6F#4@6:2G#4@8:4A4@12:2G#4@14:2
second: rest
bass: C#2@0:2G#2@3:2C#3@6:2C#2@8:2E2@11:2E2@14:2

**Bar 52** 1:42./ Final Fantasy 6 manner. I C# minor I chords: B I groove: island
lead: F#4@0:6D#4@6:2B3@8:4C#4@12:2D#4@14:2
second: F#4@8:2F#4@11:1F#4@12:4
bass: B1@0:2F#2@3:2B2@6:2B1@8:2F#2@11:2D#2@14:2

**Bar 53** 1:44 Final Fantasy 6 manner.!. C# minor I chords: C#m | groove: island
lead: E4@0:6C#4@6:2C#4@8:4C4@12:2C#4@14:2
second: C#5@10:1E5@11:1 G#5@12:3
bass: C#2@0:2G#2@3:2C#3@6:2C#2@8:2G#2@11:2E2@14:2

**Bar 54** 1:46 / Final Fantasy 6 manner / C# minor I chords: G# groove: island (fill bar)
lead: D#4@0:6C4@6:2G#3@8:6C#4@14:2
second: D#4@8:2D#4@11:1G#3@12:4
bass: G#1@0:2D#2@3:2G#2@6:2G#1@8:2D#2@11:2G#1@14:2

**Bar55**1:48IFi nal Fantasy6mannerC#minor Ichords: C#m/ Igroove: island
lead: E4@0:6F#4@6:2G#4@8:4A4@12:2G#4@14:2
second: rest
bass: C#2@0:2G#2@3:2C#3@6:2C#2@8:2E2@11:2E2@14:2

**Bar 56** 1:50/ Final Fantasy 6 manner. I. C#minor / chords: B I groove: island
lead: F#4@0:6D#4@6:2B3@8:4C#4@12:2D#4@14:2
second: F#4@8:2F#4@11:1F#4@12:4
bass: B1@0:2F#2@3:2B2@6:2B1@8:2F#2@11:2D#2@14:2
**Bar 57** 1:52/Final Fantasy 6 manner| C#minor / chords: C#m (8/16), G#(8/16)|groove: island
ead: E4@0:4D#4@4:2C#4@6:2C4@8:4A#3@12:2C4@14:2
second: C5@10:1D#5@11:1 D#5@12:3
bass: C#2@0:2G#2@3:2C#3@6:2G#1@8:2D#2@11:2C2@14:2

**Bar 58** 1:54 Final Fantasy 6 manner I C# minor I chords: C#m | groove: island (fill bar)
lead: C#4@0:8C#4@8:8
second: E4@8:2E4@11:1C#4@12:4
bass: C#2@0:2 G#2@3:2 C#3@6:2C#2@8:2 G#2@11:2E2@14:2


### The pan man's solo

**Bar 59**1:56IN64|G# minor chords: G#m |groove: solo
lead:, rest
second: D#5@2:1D#5@3:1B4@6:2D#5@8:3G#5@11:3
bass: G#1@0:2G#2@3:2D#2@6:2G#1@8:2G#2@11:2D#2@14:2

**Bar 60** 1:58 I N64 | G# minor chords: C#m I groove: solo
lead: rest
second: E5@2:2C#5@4:1E5@5:1 G#5@8:3E5@11:1
bass: C#2@0:2C#3@3:2G#2@6:2C#2@8:2C#3@11:2G#2@14:2

**Bar 61** 2:00 I N64 | G# minor | chords: D#7 I groove: solo
lead: rest
Second: A#4@0:2D#5@32G5@6:2A#5@8:3G5@11:1D#5@122
bass: D#2@0:2D#3@3:2A#2@6:2D#2@8:2D#3@11:2A#2@14:2

**Bar 62** 2:02 N64 I G# minor I chords: G#m I groove: solo (fill bar)
lead: rest
second: G#5@0:6D#5@8:1B4@9:1G#4@10:2
bass: G#1@0:2G#2@3:2D#2@6:2G#1@8:2G#2@11:2D#2@14:2


### Fugue on Miss Lady

**Bar 63** 2:04 / Mega Man manner I G# minor |. chords: G#m / groove: fugue
lead: G#4@0:4B4@4:2A#4@6:2G#4@8:3B4@11:3B4@14:2
second: rest
bass: rest

**Bar 64** 2:06 I Mega Man manner G# minor I chords: D#m | groove: fugue
lead: D#5@0:4C#5@4:4D#5@8:4C#5@12:4
second: D#4@0:4F#4@4:2F4@6:2D#4@8:3F#4@11:3F#4@14:2
bass: rest

**Bar 65** 2:08 I Mega Man manner I G# minor I chords: G#m I groove: fugue
lead: G#5@0:4D#5@4:4D#5@8:4B4@12:4
second: G#4@0:4F#4@44G#4@8:4F#4@12:4
bass: G#2@0:4B2@4:2A#2@6:2G#2@8:3B2@11:3B2@14:2

**Bar 66**2:10/Mega Man manner /G# minor 1 chords: C#m (8/16), D#7 (8/16)|groove: fugue (fill bar)
lead: C#5@0:4E5@4:2D#5@6:2D#5@8:4G4@12:2G#4@14:2
second: C#4@0:4B3@4:4D#4@8:4E4@12:4
bass: C#2@0:4G#1@4:4A#1@8:4B1@12:4


### Miss Lady, verse: everybody

**Bar 67** 2:12 I Mega Man manner I G# minor I chords: G#m | groove: lift
lead: G#4@0:4B4@4:2A#4@6:2G#4@8:3B4@11:3B4@14:2
second: D#4@2:1G#4@3:1D#4@6:1D#4@10:1G#4@11:1D#4@14:1
bass: G#1@0:2G#1@3:1D#2@6:2D#2@8:2G#2@11:1B1@12:2D#2@14:2

**Bar 68** 2:14 /Mega Man manner G# minor 1chords: G#m(8/16), D#7(8/16)1groove: lift
lead: G#4@0:2G#4@2:2F#4@4:2E4@6:2D#4@8:3G4@11:5
second: D#4@2:1G#4@3:1B3@6:1D#4@8:1G4@9:1A#4@11:2G4@14:2
bass: G#1@0:2G#1@3:1G#2@6:2A#2@8:2D#3@11:1G2@12:2A#2@14:2

**Bar 69** 2:16 I Mega Man manner I G# minor I chords: D#7| groove: lift
lead: A#4@0:2A#4@2:2C#5@4:2B4@6:2A#4@8:3C#5@11:3C#5@14:2
second: C#4@2:1D#4@3:1D#4@6:1C#4@10:1C#4@11:1C#4@14:1
bass: D#2@0:2D#2@3:1D#3@6:2A#2@8:2C#3@11:1A#2@12:2A#2@14:2

**Bar 70**2:18/Mega Man manner 1G# minor 1chords: D#7(8/16), G#m(8/16)/groove: lift (fill bar)
lead: B4@0:2B4@2:2A#4@4:2A#4@6:2G#4@8:3G#4@11:3D#5@14:2
second: D#4@2:1D#4@3:1D#4@6:1D#4@10:1G#4@11:1D#4@14:1
bass: D#2@0:2D#2@3:1D#3@6:2D#2@8:2G#2@11:1B1@12:2D#2@14:2


### Miss Lady, chorus: everybody

**Bar 71**2:20 IGe nes is / Mega DriveI G# minor chords: G#m Igroove: punta
lead: D#5@0:4B4@4:2C#5@6:2D#5@8:3B4@11:3C#5@14:2
second: D#4@2:1 G#4@6:1D#4@10:1 G#4@11:1 G#4@14:1
bass: G#2@0:2B2@3:2G#2@6:1G#3@8:2D#3@11:1B2@12:1G#2@14:1

**Bar 72** 2:22 / Genesis / Mega Drive | G# minor / chords: G#m (8/16), D#7 (8/16) | groove: punta
lead: D#5@0:2D#5@2:2E5@4:2D#5@6:2C#5@8:3A#4@11:5
second: D#4@2:1G#4@3:1D#4@6:1C#5@8:2A#4@11:1G4@12:1A#4@14:2
bass: G#2@0:2B2@3:2D#3@6:1D#3@7:1A#2@8:2D#3@11:2G3@14:1

**Bar 73**2:24|Genesis/Mega DriveIG#minor/ chords: D#7groove: punta
lead: A#4@0:2A#4@2:2C#5@4:2B4@6:2A#4@8:3C#5@11:3C#5@14:2
second: C#4@2:1D#4@6:1C#4@10:1C#4@11:1C#4@14:1
bass: D#2@0:2A#2@3:2G2@6:1D#3@8:2E3@11:1C#3@12:1A#3@14:1

**Bar 74** 2:26./ Genesis / Mega Drive 1 G# minor.1chords: D#7 (8/16), G#m (8/16)1 groove: punta (fill bar)
ead: B4@0:2B4@2:2A#4@4:2A#4@6:2G#4@8:3G#4@11:2D#5@14:2
second: D#4@2:1D#4@6:1D#4@10:1G#4@11:1D#4@14:1
bass: D#3@0:2G2@3:1G2@4:1D#2@6:1G#2@8:2B2@11:2D#3@14:1


### what Child, the refrain: everybody

**Bar 75** 2:28 I SNES G# minor | chords: B groove: lift
lead: F#5@0:8F#5@8:4F5@12:2D#5@14:2
second: D#4@2:1F#4@3:1D#4@6:1D#4@10:1F#4@11:1D#4@14:1
bass: B1@0:2B1@3:1B2@6:2F#2@8:2B2@11:1F#2@14:2

**Bar 76** 2:30 SNES | G# minor | chords: F# | groove: lift
lead: C#5@0:6A#4@6:2F#4@8:4G#4@12:2A#4@14:2
second: C#4@2:1F#4@3:1C#4@6:1C#4@10:1F#4@11:1C#4@14:1
bass: F#2@0:2F#2@3:1F#3@6:2C#3@8:2F#3@11:1C#3@12:2C#3@14:2

**Bar 77**2:32/ SNES 1 G#minor_I_chords: G#m / groove: lift
lead: B4@0:6G#4@6:2G#4@8:4G4@12:2G#4@14:2
second: D#4@2:1G#4@3:1D#4@6:1D#4@10:1G#4@11:1D#4@14:1
bass: G#1@0:2 G#1@3:1 G#2@6:2D#2@8:2G#2@11:1B1@12:2D#2@14:2

**Bar 78** 2:34 I SNES I G# minor I chords: D# 【 groove: lift (fill bar)
lead: A#4@0:6G4@6:2D#4@8:8
second: A#4@2:1A#4@3:2G4@6:2D#4@11:1G4@12:3
bass: D#2@0:2D#2@3:1D#3@6:2A#2@8:2D#3@11:1G2@12:2A#2@14:2

**Bar 79**2:36I SNESI G#minorI chords: BI groove: lift
lead: F#5@0:8F#5@8:4F5@12:2D#5@14:2
second: D#4@2:1F#4@3:1D#4@6:1D#4@10:1F#4@11:1D#4@14:1
bass: B1@0:2B1@3:1B2@6:2F#2@8:2B2@11:1F#2@14:2

**Bar 80** 2:38/ SNES | G# minor I chords: F#1 groove: lift
lead: C#5@0:6A#4@6:2F#4@8:4G#4@12:2A#4@14:2
second: C#4@2:1F#4@3:1C#4@6:1C#4@10:1F#4@11:1C#4@14:1
bass: F#2@0:2F#2@3:1F#3@6:2C#3@8:2F#3@11:1C#3@12:2C#3@14:2

**Bar 81** 2:40.| SNES / G# minor chords: G#m (8/16), D# (8/16) 1 groove: lift
lead: B4@0:4A#4@4:2G#4@6:2G4@8:4F4@12:2G4@14:2
second: D#4@2:1G#4@3:1D#4@6:1D#4@10:1G4@11:1D#4@14:1
bass: G#1@0:2G#1@3:1G#2@6:2A#2@8:2D#3@11:1A#2@12:2A#2@14:2

**Bar 82** 2:42/SNESIG#minor Ichords: G#m groove: lift(fill bar)
lead: G#4@0:8G#4@8:4G#4@12:2A#4@14:2
second: D#4@2:1G#4@3:1D#4@6:1D#4@10:1G#4@11:1D#4@14:1
bass: G#1@0:2G#1@3:1G#2@6:2B1@12:2


### Christmas Breeze: the choir and the brass

**Bar 83** 2:44. N64.1 G# minor_/ chords: G#m I groove: sung
lead: B4@0:3 B4@3:1B4@4:2 B4@6:2
second: rest
bass: G#1@0:6D#2@8:6

**Bar84**2:46|N641G#minor1chords: C#m(4/16), G#m(4/16), G#m(4/16), G#m(4/16)1groove: sung
ead: C#5@0:1C#5@1:2C#5@3:1B4@4:2A#4@6:2B4@8:4G#4@12:2A#4@14:2
second: rest
bass: E2@0:6D#2@8:6

**Bar 85**2:48_IN64|G# minor chords: G#m |groove: sung
lead: B4@0:3B4@3:1B4@4:2B4@6:1
second: rest
bass: G#1@0:6D#2@8:6

**Bar 86**2:50/N64| G#minor1. chords: D#7(4/16), D#7(4/16), G#m(4/16), G#m(4/16)/ groove: sung(fill bar)
lead: A#4@0:1A#4@1:2A#4@3:1G#4@4:2G4@6:2G#4@8:4
second: rest
bass: D#2@0:6D#2@8:6


### Home

**Bar 87**2:52/2A03 steel band|G#minor/chords: D#7(8/16), G#m(8/16)|groove: soca
lead: B4@0:2B4@2:2A#4@4:2A#4@6:2G#4@8:3G#4@11:3D#4@14:2
second: D#4@3:2D#4@6:2D#4@11:2D#4@14:2
bass: D#2@0:2A#2@4:1D#3@6:2G#1@8:2B1@12:2D#2@14:2

**Bar 88**2:542A03 steel band/G#minor|chords: D#7(8/16), G#m(8/16)1groove: soca
lead: B4@0:2B4@2:2A#4@4:2A#4@6:2G#4@8:3G#4@11:3D#4@14:2
second: D#4@3:2D#4@6:2D#4@11:2D#4@14:2
bass: D#2@0:2A#2@4:1D#3@6:2G#1@8:2B1@12:2D#2@14:2

**Bar 89**2:56/2A03 steel band1G#minor_1. chords: D#7(8/16), G#m(8/16)|groove: soca
soca
lead: B4@0:2B4@2:2A#4@4:2A#4@6:2G#4@8:3G#4@11:3D#4@14:2
second: D#4@3:2D#4@62D#4@11:2D#4@14:2
bass: D#2@0:2A#2@4:1D#3@6:2G#1@8:2B1@12:2D#2@14:2

**Bar 90** 2:58 I 2A03 steel band I G# minor 1 chords: G# I groove: soca (fill bar)
lead: G#4@0:14
second: C5@0:14
bass: G#1@0:14

### Drum patterns(groove)

Each line is one bar of 16 sixteenths. Capital = accent. kick K k; snare S s, g = ghost; hi-hat X x,, soft, o open; grater G long, r short; cowbell C; bongo H high, L low.

**intro**: bongo--H---L- -H--Lh- grater hat
**island**: kick 'K-. -k-K- snare g-gs hat X-X X-X, X-X, X-0- bongo --H- -L--H- grater
**lift**: kick K- -k- K-K- snare hat cowbell bongo H-L -HL-: grater
K- K X:
K X grater
**punta**: kick K-- -k-: -K- snare hat X-0-X-0-X-0-X-0-; grater cowbell C---
**soca**: kick K- -K- -K- snare hat cowbell C---C--CC-- bongo -H- -l--h-
S0 -0- -0-
-K Sg -0- --0---0-
**breeze**: kick K- ---K- snare hat X-,-X-,-X-,-X-0-: grater bongo --H----L--H---
-X--X-0-
**sung**: kick hat
K: K
**solo**: kickK-----k-K--k-- snare, X-,, x-,, x-, o'; bongo "-H---L--H--H-L--"; cowbell" c-.-c------C---; grater
hat
--- -r---r---r---
**fugue**: hat X---X---X---X-- bongo
X- H

Every, fourth bar of a section is a fill: one player takes it (in turn: snare, bongos, cowbell, toms with grater).
fiil l: snare----g-g-s-gsgsss'; kickK--- --K-----K- hat X-X-X-
fill 2: bongoH-HL-HLH-LHHLHLL; kickK--
-K- snare
fill 3: cowbellc--c--C-C-C-cc-c'; kick K--K--K- snare 9-9
fill 4: tom -h-hm-mll; grater kick
r-r-G

# 4. The engine files, one line each

## The two engines

engines/,_init_-py': Names the two engines,, music and art, and marks the folder as Python code.
engines/ladder.py': Lets an optional small claude model pick among ready-made answers; without it,, the free answer stands.
engines/music/RUNBooK.md': How to install, run, check and troubleshoot the music engine, with its limits and measured results.
engines/music/_init_.py': Sets the music engine to one maths thread, so the same sound gives the same result.
engines/music/_main.py: The music engine's command line: give it a sound file and an output folder.
engines/music/engine.py': Runs the whole music job: prepare sound, hear notes, set tempo, render styles,, record how.
engines/music/picks.py: The two choices a modei may make, tempo and which instrument leads, each checked by a measurement.
engines/music/stages.py: Redoes single steps of a music run, records where notes came from, and checks file fingerprints.
engines/art/RUNBooK.md': How to install, run and check the art engine, what drawings work, and what it cannot do.
engines/art/_init_.py': States the art engine's steps, from line drawing to video, and marks the folder as Python code.
engines/art/main.py': The art engine's command line: runs one step or all,, records each, and verifies the results.
engines/art/common.py: Shared art tools: the NES colours, picture handling,, shape finding and the optional model choice.
engines/art/lines.py: step l: cleans a scan or photo of a drawing into black lines and cioses small gaps.
engines/art/concept.py: step 2: colours the closed areas in NES colours and lays out a concept sheet.
engines/art/sprites.py': step 3: shrinks the coloured drawing into a small outlined game sprite within strict colour limits.
engines/art/animation.py': Step 4: makes idle, bob, blink, wind-up and hurt frames by moving and redrawing the sprite's pixels.
engines/art/video.py': step 5: makes an animated GIF of the moves on a snowy night.
engines/art/examples/draw_examples.py': Draws the three example line drawings used to try the art engine.
engines/art/examples/ghost.png: Example input: a clean line drawing of a round ghost with mittens, scarf and holly.
engines/art/examples/ghost_rough.png': Example input: the ghost with shaky broken lines, speckles and uneven light, to test cleanup.
engines/art/examples/knight.png': Example input: a line drawing of a toy knight with a wooden sword.

## The fight

patterns/make_belize.py': Defines the Belize fight's ten attacks in code and writes the attack data. Change attacks here.
patterns/belize_xmas.json': Generated data for those ten attacks: every shot's timing, position, movement and picture.
enemies/belize_xmas.json': The Belize Father Christmas himself: health, attack order, encounter setup, dialogue and talk options.
enemies/make_belize_art.py: Draws the Belize Father Christmas's poses and portrait, the seaside background and the things he throws.
enemies/make_sorrel_art.py': Makes the red sorrel punch pictures (splash, burning squares, bottle), mostly by recolouring other bosses' art.

## The dodge engine

'bhe/_init_-py,: One line naming the dodge engine; marks the folder as Python code.
bhe/ main_, py: The command line: list, play, watch, record, replay. prove and time attacks. or check game logs.
bhe/arena.py: The heart of the engine: runs one attack step by step in whole numbers, including hits.
'bhe/recipe.py: Reads an attack's written recipe, rejects bad fields and turns it into timed spawns.
bhe/fixed.py: whole-number maths and seeded randomness, so the game and Python get identical results.
'bhe/attacks.py: Lists every way the game can play each attack: which enemy. stage and speed.
bhe/dodge.py': Searches for a no-hit route through an attack that a human hand could play.
'bhe/prove.py: Finds, stores and rechecks the no-hit routes for every attack the game can play.
'bhe/all_seeds.py: Collects enough routes to dodge a random attack on every possible random seed.
'bhe/all_seeds. c': Fast c checker that tests a set of routes against billions of random seeds.
bhe/checks.py': Lets the game's data checker validate attacks that use this engine's extra features.
bhe/replay.py: Records a run's key presses and a fingerprint per step, then confirms it replays identically.
bhe/vectors.py: Produces recorded test runs used to check the game-language copy of the engine against Python.
bhe/bots.py': Stand-in players (still, wandering,, scripted) for recording runs without a keyboard.
bhe/bench.py': Times how long one step of the engine takes under heavy load.
bhe/spots.py': Finds places where a player can stand through a whole attack and never be hit.
bhe/window.py: A plain desktop window for playing an attack yourself or watching a recorded run.
proofs/dodges.json': Saved key-press routes that get through attacks unhit, including the Belize fight's; the engine rechecks them.

## The fight music

web/themes/belize.py': Tells the web page which music the Belize fight plays: the medley recording, plus a chip version.
tunes/init_.py: Empty file that marks the folder as Python code.
tunes/miss_lady_dramatic.py': The main song: notes, chords and drums of the minor-key Christmas medley the console versions play.
tunes/medley.py: Builds the fight recording by passing the song between console styles and saving a seamless loop.
tunes/medley.ogg: The finished fight music you can listen to: a 180 second loop changing console styles.
tunes/medley_record.txt': Saved fingerprints of the medley's ingredients and result, so unexpected sound changes are caught.
tunes/breeze_verse.py': Arranges the christmas Breeze verse in F minor, two bars and a pickup, for the medley.
tunes/christmas_breeze.py': piays the Christmas Breeze chorus plainly, twice, so its notes can be checked by ear.
tunes/christmas_breeze.tune': The Christmas Breeze chorus written as text notes. The song is not public domain.
tunes/christmas_breeze_verse.tune: The christmas Breeze verse written as text notes. The song is not public domain.
tunes/choir_voices.py': Makes a synthetic choir singing the Christmas Breeze chorus, using a speech synthesiser.
tunes/christmas_breeze_choir.txt': The generated choir sound samples the song plays. Do not edit by hand.
tunes/miss_lady.py: A standalone punta-rhythm version of Good Morning Miss Lady; the main song borrows from it.
tunes/miss_lady_verse.tune': The Good Morning Miss Lady verse written as text notes, chords and drums.
tunes/miss_lady_chorus.tune': The Good Morning Miss Lady chorus written as text notes, chords and drums.
tunes/pad.html A browser music pad: click or play notes, hear them, copy the tune as text.
tunes/tune.py: Reads that text tune format and reports any bar whose lengths do not add up.
tunes/hear.py': Turns a tune into sound and a moving picture of its notes, shown on screen.

## Console and chip versions

web/chip.py': Describes songs for the original NES sound chip and exports them for the Fami Tracker music program.
web/page/chip.js: Turns the NES chip's instructions into actual sound samples.
web/expansion.py: Adds six extra NES-era sound chips to a song, with their limits and Fami Tracker export.
web/page/expansion.js': Turns the six extra chips' instructions into actual sound samples.
web/samples.py': Makes the NES recorded-style drum samples from maths, without any, recording.
tunes/expansions.py': Plays the main song once for each of the six extra NES-era chips.
tunes/mm_take.py: Plays the main song on the plain NES in the manner of Mega Man stages.
tunes/genesis_take.py: Arranges the main song for the Sega Mega Drive and writes its sound and clip.
tunes/snes_take.py': Arranges the main song for the Super Nintendo in a 16-bit action game style.
tunes/n64_take.py: Arranges the main song in a Nintendo 64 platform game style.
consoles/__init_-py: Empty file that marks the folder as Python code.
consoles/mm.py': Mega Man style playing habits for the NES: echoes, fast chords, galloping bass and drum samples.
consoles/genesis.py: Mega Drive music engine: instruments and drums, exports a vGM music file and renders it.
consoles/genesis_chips.js: Imitates the Mega Drive's two sound chips, turning a VGM file into audio.
consoles/snes.py: Super Nintendo music engine: turns notes into an spc music file and renders it.
consoles/snes_samples.py': Builds every Super Nintendo instrument sound from maths.
consoles/snes_brr.py': Encodes and decodes BRR, the Super Nintendo's compressed sound sample format.
consoles/snes_spc.py': Builds the spc file: a tiny playback program, the song data and the samples.
consoles/snes_dsp.js': Imitates the Super Nintendo sound hardware to turn an spc file into audio.
consoles/snes_amk.py ': Exports the notes for the Add Mus ick hacking tool, for hand editing. Never compiled or verified.
consoles/n64.py': Nintendo 64 style sample player: writes MIDI and Sound Font files, then renders audio from them.
consoles/n64_bank.py: Builds every Nintendo 64 style instrument sample from maths.
consoles/n64_mix.js': The Nintendo 64 style mixer: blends the playing samples into stereo with reverb.
consoles/n64_record.txt': Saved fingerprints of the approved Nintendo 64 version, for spotting changes.

## The arranger(hears songs)

arranger/, init_-py': Empty file that marks the folder as Python code.
arranger/listen.py: start here to transcribe: takes a sound file and writes the notes it hears.
arranger/listen_front.py': Turns a sound file into a grid of loudness over time and pitch.
arranger/listen_net.py': Defines the two small neural networks, one for pitched notes and one for drums.
arranger/listen_decode.py': Turns the networks' guesses into notes and estimates the tempo.
arranger/listen_search.py': Improves the notes by playing them back and keeping changes that better match the input.
arranger/listen_lessons.py: Turns made-up, songs into training data for the networks.
arranger/listen_train.py: Trains the two listening networks from that training data.
arranger/listen_pitched.npz: The trained numbers (weights) of the pitched-note network.
arranger/listen_drums.npz': The trained numbers (weights) of the drum network.
arranger/gen.py: Invents random practice songs, each with its exact notes and matching sound.
arranger/band.py: Plays a note file as a fuli stereo band, making every instrument from maths.
arranger/judge.py: Scores how closely one set of notes, or one sound, matches another.
arranger/songs.py: Writes the project's own songs as note files to test the listener against.
arranger/notes.py ": Defines the note file format shared by the listener, players and scorer.
arranger/roles.py: Works out from a note file the tune, second line, chords, bass and drums.
arranger/house.py': Renders a note file in any console style; handles the NES styles itself.
arranger/house_consoles.py': Arranges and renders note files in Mega Drive, Super Nintendo and Nintendo 64 styles.
arranger/shouts.py: Makes synthetic shouts and a record scratch for the Mega Drive style.
arranger/shouts.txt': The saved shout samples, so rendering needs no speech synthesiser. Do not edit.

## The web page

'show.py': Films the real game playing itself, with sound, optionally before and after a change.
web/_init_-py: Marks the foider as Python code and explains it runs the game in a browser for testing.
'web/main_.py': Builds the web page when you run the web folder as a Python module.
web/build.py: Packs the game, engine, art and music into one self-contained HTML page.
web/gml.py: Translates the game's Game Maker code into Javascript, refusing anything it does not understand.
web/music.py': Rearranges the game's own music for the NES chip and packs tunes for the page.
web/page/page.html': The page's layout and styling: game screen and side controls.
web/page/main.js': Runs the page controls: choose fights, autopilot, record dodges, set music and full screen.
web/page/runtime.js: Recreates the Game Maker functions the game needs for drawing, files, input and sound.
web/page/command.js': The command box: type a plain sentence to change fights or settings, or start a tour.
web/themes/_init_, py: Finds every boss tune in the themes folder automatically and lists what each must provide.
boss
web/themes/atlas.py': Atlas boss tune,, in soca and_calypso style.
web/themes/error.py': ERoR boss tune: help-desk hold music that gradually breaks down.
web/themes/hadrian.py: Hadrian boss tune, a driving piece built on falling half steps.
web/themes/konrad.py: Konrad boss tune, built around a ticking clock.
web/themes/mika.py': Mika boss tune, cheerful and grand with sudden turns.
web/themes/mollie.py': Mollie boss tune, a clumsy end-of-the-pier band piece.
web/themes/morgan.py: Captain Morgan boss tune: a stumbling naval march that becomes a drunken dance.
web/themes/prometheus.py: Prometheus boss tune, a quick shuffle.
web/themes/soton.py': The Soton student boss tune,, a pompous parade march.
web/themes/star.py: A quiet background tune, for the public service announcement star, under a jingle.
web/themes/uriel.py': Uriell boss tune, a waltz that grows from whistling to sky-sized.
web/themes/xmas.py': Father Xmas boss tune: public-domain Christmas melodies turned mostly minor, joined into one medley.

## Saving and backups

gate.py': The way to save work: tests staged changes and commits only if every check passes.
book.py: Writes two backups outside the game folder, checks them, and can rebuild the project.
share.py': Makes the one-file packed backup that can restore the project, extract files or merge history.

# 5. Rebuild the video

## Rebuild the video, exactly

You need this computer's game folder and engine folder (see "what it is") and this page.
Already installed here: Python 3.12 with Pillow, NumPy, SciPy and Playwright with its Chromium, ffmpeg, node and mpv.

The video was made from saved version 536547e of the project, not the newest one (the newest has later sound fixes, so its music
would differ). The game footage on the left was recorded live, so it is kept as a file: out/handoff/footage.webm
(sha25699dbccaf89f96dd637fde3fa9a2abd6fa56doboc91bc42b174fefbb4be934cda). Filming again gives the same fight but never the same frames.

"w' is a new work folder. It must not exist yet: if it does, pick another name. "p' is the game folder. Nothing in it is changed.

."bash
W=/home/me/nigmas
P=/home/me/Uploads/primordial-paradox
mkdir sw && mkdir -p $w/bullet-hell-engine/out/clips!l echo "sToP: $w is already there, pick another w"
git -C sP/bullet-hell-engine archive 536547e I tar -xf --C $w/bullet-hell-engine
cp.$P/bullet-hell-engine/out/handoff/footage.webm $w/bullet-helt-engine/out/ciips/nigmas-raw.webm


Save the program below, exactly as it is, as sw/join.py. It draws the 90 information panels (one per bar). puts each beside the
footage, adds the progress bar, and lays the fight music under it as the only sound. Then run it (about 2 minutes):

python
""The endless video: the filmed fight on the left with its sound left out, a panel on the right that says what is playing, and the
fight medley as the only sound (no effects)."n.
import subprocess
from PIL import Image, Image Draw, Image Font
import show
from tunes import medley, miss_lady_dramatic as d

W, H=512,720
work = show. CLIPS /"loop3"
work. mkdir(parents=True, exist_ok=True)
BOLD, PLAIN=show. FONT,"/usr/share/fonts/truetype/dejavu/DejaVuSans. ttf"
font = lambda size, face=BOLD: Image Font. truetype(face, size)
STYLES={
"2ao3":("Plain NES (2A03)","Steel band on the console's own five voices"),."vrc7":("Konami VRC7","NES plus 6 voices of FM; the choir sings")
"vrc6":("Konami vRc6","NES plus 2more pulses and a sawtooth"),"mmc5":("Nintendo MMC5","NES plus 2 extra pulse voices"),
"s5b":("Sunsoft 5B",,"NES plus 3 square voices"),"genesis":("Sega Genesis, Sonic manner","FM chip, drum samples and our own shouts")
"castlevania": ("Castlevania manner","Driving arpeggios and a hard minor bass"), "fds": ("Famicom Disk System","NES plus 1 wavetable voice").
"n163":("Namco 163","NES plus wavetables; the choir sings"),"ff6":("SNES, Final Fantasy 6 manner", "strings, choir and harp"),
"n64":("Nintendo 64, Mario 64 manner","Sampled band with reverb"),"mm":("Mega Man manner",,"Echoed leads and galloping bass"),
"snes":("SNES, Mega Man X manner","Rock guitar, slap bass, echo"),"verse":("NES steel band","The verse of Christmas Breeze"),

TUNES = (("Carol of the Bells",("Carol of the Bells","Mykola Leontovych, public domain")),
("christmas Breeze",("Christmas Breeze","by Gordon Solomon, NoT public domain")),
("what Child", ("what child Is This","the oid tune Greensleeves, traditional")),
("God Rest",("God Rest Ye Merry, Gentlemen","English carol, traditional")),
("pan man",("The pan man's solo","new, written for this arrangement")),
("Fugue",("Good Morning Miss Lady","Belizean folk song, as a fugue")),
("Miss Lady",("Good Morning Miss Lady","Belizean folk song"))
("Home",("Good Morning Miss Lady","her last line, to close")))
clock=lambda seconds: f"(seconds//60):(seconds%60:02d)"
chords, sections, lines = d. chords(), medley. sections(), []
for bar in range(medley. BARS):
verse - medley. VERSE_AT <= bar < med Ley. VERSE_AT + medley. VERSE_BARS
Song =bar if bar<medley. VERSE_AT else bar -medley. VERSE_BARS
at = max(i for i, (start, _)in enumerate(medley. PLAN)if start <= bar)
style, after = STYLES[medley. PLAN[at][1]], medley. PLAN[(at + 1) % len(medley. PLAN)]
name = [n for n, first in sections if first <= barl[-i]
image=Image. new("RGB",(w, H),(14,14,22))
draw=Image Draw. Draw(image)
y = 14

def put(text, size=19, colour="white", face=PLAIN, gap=6):
global y
line=
for word in text. split():
if draw. textlength(f"(line)(word)". strip(), font=font(size, face))>w-36 and line:
draw. text((i8, y), line, font=font(size, face), fill=colour)
y, line = y + size + 4, word
else:
line=f"(line} (word)". strip()
draw. text((18, y), line, font=font(size, face), fill=colour)
y += size + gap

put("FATHER NIGMAS",30,(255,200,60), BOLD)
put("Vs ANTHR WGE KUK",22,(120,255,200), BOLD)
put("Hafa adai, Guam! A Belize_Christmas", 17, (190, 190, 200), gap=18)
put("STYLE",15,(120,200,255), BOLD,4)
put(style[0],27,"white", BOLD)
put(style[1], 17)
y+=16
put("SECTION",15,(120,200,255), BOLD,4)
put(name. replace("(Gordon Solomon)",""),22,"white", BOLD)
y += 16
tune=("christmas Breeze, the verse","by Gordon Solomon, NoT public domain)if verse else next(s for mark, s in TUNEs if mark in name)
put("TUNE", 15, (120, 200, 255), BOLD, 4)
put(tune[o],21,"white", BOLD)
put(tune[1], 17, (255, 17e, 120) if "NoT" in tune[1] else "white")
y+= 16
key ="F minor" if verse or 40 <= song < 44 else "c sharp minor" if 48 <= song < 56 else "G sharp minor"
put(f "Bar [bar + 1) of (medley. BARS) (key) 120 beats a minute,17,(255,220,120))
here = (["A#m","c"] if bar -- medley. VERsE_AT else ["Fm "J) if verse else [c for c, since, long in chords if since < (song + 1) * 16 and since + long > song * 16]
put("Chords in this bar:"+" ". join(here). replace("A#m","Bbm"),17,(255, 220, 120))
draw. text((18, H - 92), "NEXT STYLE", font=font(15), fill=(120, 200, 255))
draw. text((18, H - 70), f"[STYLEs[after[1]][o]) at (clock(after[o] * 2)}", font=font(18, PLAIN), fill="white")
image. save(work /f"(bar:2d).png")
lines += [f" file'(bar: o2d).png'","duration 2"]
(work /"bars.txt"). write_text("in". join(lines +[lines[-2]])+"\n")
seconds = medley. BARS * 2
clip= show. CLIPS /"nigmas-loop.webm"
graph =("[0: v]fps=30, setpts=PTS-STARTPTS[game];[1: v]fps=30, setpts=PTS-STARTPTS[panel];[game] [panel]hstack=inputs=2[two];"
f" color=c=0x505060: s=476x8: r=30[rail]; color=c=0xffc83c: s=476x8: r=30[fill];[rail][fill]overlay=x="-476+476*t/(seconds]: y=0: eval=frame[bar];"
"[two][bar]overlay=x=786: y=696: shortest=o[v]"】
subprocess. run(["ffmpeg","-v","error", "-y","-i", str(show. cLIPs / "nigmas-raw.webm"),"-f","concat", "-safe","e","-i", str(work / "bars.txt"),
"-i", str(medley. ouT),"-fiiter_complex", graph,"-map","[v]","-map", "2: a","-t",. str(seconds),"-c: v","iibvpx",
"-deadline","realtime","-cpu-used","8",""-b: v","3m","-threads"," "-cia","iibopus","-b: a","192k","-ac",""2",
"8". "-c: a",
str(clip)l, check=True)
print(clip)


"bash
cd,$w/bullet-hell-engine && PYTHON DONT WRITE BYTE CODE=1 PYTHONPATH=. Python3 sw/join.py


The video issw/bullet-hell-engine/out/clips/nigmas-loop.webm. It is the same video the project keeps as
out/clips/father-nigmas-loop.webm'; rename it if you like. To show it looping: mpv --loop-file=inf'and that path.

### How to know it is right

Check ICommand (fromsw/bullet-hell-engine')IMust giveI
----1-1
The90panels. cat out/clips/loop3/??.png,/sha256sum/8535b5e60dc3a07891cd91do90ff8a6b10399564d2ca734b674cacee6foc1b57
The sound Iffmpeg -v error -i out/clips/nigmas-loop.webm -map o: a -c copy -f md5 -* IMD5=802b617a153591942f5424b9b99ad71d
Size and length ffprobe -v error -show_entries stream=width, height -show_entries format=duration -of compact out/clips/nigmas-loop. webmI 1280 x 720, 180.008 s

The picture cannot be matched bit for bit: the video encoder changes its own speed while it runs, so two runs differ a little. Against
the original video, ffmpeg -i oRIGINAL -i NEw -filter_complex psnr -f null -(only after a rebuild from the saved footage) should report an average near 41 dB and no frame under
about 30 dB, which looks the same to the eye. The original is out/clips/father-nigmas-loop.webm in the project
(full path"/home/me/Uploads/primordial-paradox/bullet-hell-engine/out/clips/father-nigmas-loop.webm sha256
d419a316420fcb3ca50f1e713cbe667f0931cc8b3dc4e6997f8d016c4a45f271).

## Film the fight again from nothing (optional, about 15 minutes)

This needs the game's own files beside the engine, because the web page is built from both. The commands below film the fight **as
it was**(saved version536547e').

**To film a changed fight,** replace the'git -... line below with this one, which takes the engine folder as it is now, saved or
not. The music and panel then also come from the engine folder as it is now, so the sound check below will not match, and that is right.

."bash
(cd $P/bullet-hell-engine && tar -cf ---exclude=./out --exclude=./. git.) I tar-xf --c $w/bullet-hell-engine


""bash
W=/home/me/nigmas-film # a new folder; if it is there already, pick another name
P=/home/me/Upioads/primordial-paradox
mkdir sw && (cd $P && tar -cf ---exclude=./bullet-hell-engine.) I tar -xf --C $w
mkdir-p$w/bullet-hell-engine/out/clips
git,-c $p/bullet-hell-engine archive 536547eItar-xf-.-C $w/bullet-hell-engine
cd$w/bullet-hell-engine&&python3-mweb #builds out/web/game.html


Save the program below assw/film.py. It opens the built page in a hidden browser, ticks the boxes auto (the computer plays),
zed(it uses the Z power) and hush,, starts the fight and records the game picture for 182 seconds. Then save "join.py (above)
as sw/join.py too, and run both. Keep the machine quiet while it films, or frames drop.
python
The Belize fight with its new names and lines, played by the autopilot for one pass of the medley. Only the picture is kept.""
import base64
from pathlib import Path
from playwright. sync_api import sync_playwright
import show

raw=show. CLIPS/"nigmas-raw.webm"
raw. parent. mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
browser = p. chromium. launch(args=["--autoplay-policy=no-user-gesture-required", "--mute-audio"])
page =browser. new_page(view port-{"width":1i40,"height":8oo))
page. goto(f"(Path(show. PAGE). as_uri())?fight=belize&power=flash")
page. evaluate("sready")
for box in ("#auto","#zed","#hush"):
page. locator(box). check()
page. locator("#game"). focus()
page. keyboard. press("shift")
page. wait_for_function("$global. pp?. battle?. arena?. bhe", timeout=6oooo)
page. evaluate(show. START)
page. wait_for_timeout(1820oo)
page. evaluate("scut()")
raw. write_bytes(base64. b64decode(page. evaluate("sfilmed")))
browser. close()
print(raw, raw. stat(). st_size)


"bash
cd $w/bullet-hell-engine
PYTHON DONT WRITE BYTE CODE=1 PYTHONPATH-. python3 $w/film.py #writes out/clips/nigmas-raw.webm
PYTHON DONT WRITE BYTE CODE=1 PYTHONPATH=. Python3 $w/join.py #writes out/clips/nigmas-loop.webm


### Check a filmed video

The panel, sound and size checks in the table above apply here too (run them from/home/me/nigmas-film/bullet-hell-engine'; the
panei and sound values hold only for saved version536547e'). The picture will not match frame for frame, and those checks do not
look at the game half at all, so also do both of these:

"""bash
cd/home/me/nigmas-film/bullet-hell-engine
ffmpeg -hide_banner -nostats -i out/clips/nigmas-loop.webm -map o: v -vf "crop=768:720:0:0, freeze det ect=n=-6odB: d=2"-f null- 2>&1 I grep freeze Il echo "no freeze of 2 s or more"
ffmpeg-v error-y-i out/clips/nigmas-ioop.webm-vf" fps=1/15, scale=426:240, tile=3x4"-frames: v 1 out/sheet.png


Then open out/sheet.png. Every one of the twelve pictures must show the fight on the left (a beach, the boss, the little heart)
and the panel on the right. A biack or unchanging left half means the filming failed.

# 6. Picking the work up

**state:** the work was closed by the owner on 23 December 2026. Nothing is waiting: Start again only when asked.
**The video and the newest project differ in sound.** The video uses saved version536547e: The newest version mends a few notes
(a shorter lead in to God Rest Ye, and clashing strums in one chip style)., To make a. video with the newest music, use'HEAD' in
place of 536547e in the commands above, and expect the panel and sound checks to differ.
**To change the fight:**edit patterns/make_belize.py(attacks and shouted lines)or enemies/belize_xmas json(names, talk,
phases). run python3patterns/make_belize.py, then python3-mbheprove(every attack must stay dodgeable).
**To change the music:** see "How to change the music" in part 2.
**To save a change:** stage it and run python3 gate.py save MEs SAGEFILE'. It tests everything and only then commits. Anything a
player sees. or hears needs the owner'syes first ('cLAUDE. mdin the project says how)..'REBUILD. mdmust get a line with every save.
**The rebuild book**'PP-engine-rebuild-book.md', beside the game folder, holds every file as text."out/ENGINE-FILES.txt'has the
codes to check the two engines' files.
This page and 'out/handoff/ are on this computer only. They are not in git or in the backup.

---

## Capture coverage

This section is capture metadata, not part of the original HANDOFF.md.

- Source: `taiga-captures/scroll-watch.jsonl` frames, `taiga-captures/scroll-fast/` images.
- Frames used: 66 of 66 selected frames (time range 23:07:01 to 23:50:16).
- Captured content lines (non blank): 1282.
- Captured file lines including blank separators: 1587.
- Frames contributing no unique lines: 0.
- Scroll coverage gaps (no frame covers this document y range): 0
- Suspected OCR-missed lines (coord gap above 24 px with no blank line recorded): 15.
  - after content line 25 (29.5 px): `Time Music (style, part)IAttacks on screen` -> `0:00 to 0:08 steel band, plain NEsI Welcome Drink (going on)`
  - after content line 87 (33.0 px): `**Lines:**0.3"HAFA ADAI!SIT. EAT."2.4"I GET STUCK IN CHIMNEYS."4.4"NO?TOO BAD. MORE CAKE."` -> `**what comes**`
  - after content line 144 (40.3 px): `8. 12.2 s (12.1 to 12.3): column4middle(159,120). stay. It is the one safe seat.` -> `### 3. Know Your Customer(m4_bz_kyc)`
  - after content line 168 (24.7 px): `**LineS:**0.3"AS HELL. IN AS HELL."7.2"IN AS HELL. IN AS HELL.` -> `**what comes**`
  - after content line 192 (35.6 px): `**Lines:** 0.3"NOT A HAVEN."2.7"TAX NEUTRAL." 7.3"ONE ADDRESS. MANY FRIENDS."` -> `**what comes**`
  - after content line 205 (31.5 px): `5. 8.9 s (8.6 to 9.2): go to (64, 105) and stay.` -> `### 6. Mum's Extra Shift ('m4 bz shift')`
  - after content line 419 (30.9 px): `File: arranger/house.py('castle()"), fed by arranger/songs. pyandarranger/roles.py.` -> `### 8.1:2oto 1:24, bars 41and 42: steel band, the added verse`
  - after content line 491 (30.0 px): `File: tunes/snes_take.py, sound by" consoles/snes.py.` -> `### 16.2:44 to 2:52, bars 83 to 86: N64, choir and brass`
  - after content line 521 (31.0 px): `To change I EditI` -> `Miss Lady notes It unes/miss_lady_verse.tune, "tunes/miss_lady_chorus.tune`
  - after content line 525 (26.3 px): `Bells, what Child, God Rest, fugue, solo, ending! tunes/miss_lady_dramatic. Py(BELLs, CHIL` -> `ChordsIcHoRDs'in tunes/miss_lady_dramatic.py; for the verse, CHORDsin tunes/breeze_verse.p`
  - after content line 545 (48.5 px): `Add.-clip'to also make'out/clips/medley.webm', which names each style as it plays.` -> `## Notes and chords, all 90 bars`
  - after content line 664 (25.3 px): `**Bar28**0:54/Sunsoft5B/G#minor1chords: D#7_(8/16), G#m(8/16)\|groove: island(fill bar)` -> `lead: B4@0:2B4@2:2A#4@4:2A#4@6:2G#4@8:3G#4@11:3D#5@14:2`
  - after content line 743 (40.4 px): `bass: C2@0:3G2@6:2F2@8:3 Eb2@12:2 Bb2@14:2` -> `### Christmas Breeze: the choir, G sharp minor`
  - after content line 785 (30.6 px): `bass: B1@0:2F#2@3:2B2@6:2B1@8:2F#2@11:2D#2@14:2` -> `**Bar 57** 1:52/Final Fantasy 6 manner\| C#minor / chords: C#m (8/16), G#(8/16)\|groove: isl`
  - after content line 1231 (27.0 px): `as sw/join.py too, and run both. Keep the machine quiet while it films, or frames drop.` -> `python`
- Multi-frame dedupe: identical adjacent clusters with coord error within 40 px were merged.

### Frames

| Frame | Time | Thumb top | Content lines contributed |
|---|---|---|---|
| 230701-7c3785f56fba.jpg | 23:07:01 | 105 | 47 |
| 230733-79375565bdd6.jpg | 23:07:33 | 118 | 50 |
| 230733-55740c111883.jpg | 23:07:33 | 128 | 54 |
| 230733-5d6cc738e8e3.jpg | 23:07:33 | 141 | 50 |
| 230734-bb12f7bd82f4.jpg | 23:07:34 | 155 | 47 |
| 230734-9487b25d1f3b.jpg | 23:07:34 | 169 | 48 |
| 230734-2bbb93f2e4fb.jpg | 23:07:34 | 197 | 49 |
| 230734-9a1f341aa305.jpg | 23:07:34 | 201 | 48 |
| 230735-c1364f69ce50.jpg | 23:07:35 | 211 | 47 |
| 230736-3446d2451f80.jpg | 23:07:36 | 229 | 47 |
| 230736-2c4940dd1eb7.jpg | 23:07:36 | 238 | 50 |
| 230739-5df5e2ceac13.jpg | 23:07:39 | 248 | 47 |
| 230740-98f0d48a6729.jpg | 23:07:40 | 257 | 50 |
| 230740-92baa628f3d9.jpg | 23:07:40 | 271 | 50 |
| 230741-8b24bac458e5.jpg | 23:07:41 | 280 | 51 |
| 230741-5683c45d543a.jpg | 23:07:41 | 285 | 51 |
| 230741-2a5a04eeed33.jpg | 23:07:41 | 298 | 51 |
| 230741-2a3dede13cd3.jpg | 23:07:41 | 308 | 54 |
| 230742-edd8a1340daa.jpg | 23:07:42 | 321 | 51 |
| 230747-ca2c3289059b.jpg | 23:07:47 | 335 | 57 |
| 230747-7d3c8d0619cc.jpg | 23:07:47 | 340 | 54 |
| 230747-f946d18cf062.jpg | 23:07:47 | 345 | 55 |
| 230748-4c2497269e01.jpg | 23:07:48 | 363 | 57 |
| 230748-41355a0513df.jpg | 23:07:48 | 372 | 57 |
| 230749-449c15a9ac39.jpg | 23:07:49 | 381 | 57 |
| 230749-c25b3109731f.jpg | 23:07:49 | 395 | 57 |
| 230750-e0a28daf9ebe.jpg | 23:07:50 | 409 | 57 |
| 230750-539b8dff5a1c.jpg | 23:07:50 | 423 | 56 |
| 230750-4ff17757fa13.jpg | 23:07:50 | 441 | 51 |
| 230751-a03f464c391d.jpg | 23:07:51 | 451 | 44 |
| 230751-4f7fb1952331.jpg | 23:07:51 | 465 | 42 |
| 230751-4f6df2ba35d2.jpg | 23:07:51 | 483 | 45 |
| 230751-a0dbe31275b9.jpg | 23:07:51 | 492 | 48 |
| 230754-5dd244bdb83a.jpg | 23:07:54 | 511 | 47 |
| 230754-10aa59c6f094.jpg | 23:07:54 | 538 | 47 |
| 230754-2b6f99d46b11.jpg | 23:07:54 | 548 | 48 |
| 230755-84dede92482a.jpg | 23:07:55 | 566 | 48 |
| 230755-6077e4de2ec1.jpg | 23:07:55 | 580 | 48 |
| 230755-a2221dbb22d6.jpg | 23:07:55 | 589 | 46 |
| 230755-f57e71c27749.jpg | 23:07:55 | 608 | 46 |
| 230756-8f6d79afd263.jpg | 23:07:56 | 617 | 47 |
| 230756-25c47d812db5.jpg | 23:07:56 | 635 | 47 |
| 230756-266efbb4ed06.jpg | 23:07:56 | 654 | 48 |
| 230757-5b3318a6ba2c.jpg | 23:07:57 | 663 | 48 |
| 230757-b7ce4653d35d.jpg | 23:07:57 | 668 | 46 |
| 230757-35da4ec7f7c4.jpg | 23:07:57 | 691 | 47 |
| 230757-639d77d1826c.jpg | 23:07:57 | 695 | 46 |
| 230757-f35a284cf60c.jpg | 23:07:57 | 700 | 46 |
| 230757-f36e953fa158.jpg | 23:07:57 | 718 | 48 |
| 230758-8948660d52ce.jpg | 23:07:58 | 737 | 47 |
| 230758-58ed579d647f.jpg | 23:07:58 | 755 | 54 |
| 230759-76f5d5f195cf.jpg | 23:07:59 | 769 | 57 |
| 022304-fedac3f88419.jpg | 02:23:04 | 784 | 56 |
| 230800-405a781f07e7.jpg | 23:08:00 | 797 | 57 |
| 022305-383878d68e63.jpg | 02:23:05 | 812 | 59 |
| 231431-0e4ba0899b74.jpg | 23:14:31 | 825 | 59 |
| 231652-6c442cb16974.jpg | 23:16:52 | 843 | 58 |
| 022305-ce5fc5b43f5b.jpg | 02:23:05 | 858 | 51 |
| 231653-b4c36059465a.jpg | 23:16:53 | 875 | 50 |
| 231655-83eaeccc42ff.jpg | 23:16:55 | 886 | 55 |
| 022304-27c4162630ca.jpg | 02:23:04 | 904 | 60 |
| 022303-19d0044fb8e9.jpg | 02:23:03 | 923 | 54 |
| 022303-a120e4ad4a58.jpg | 02:23:03 | 932 | 50 |
| 231654-07c8526f525f.jpg | 23:16:54 | 940 | 47 |
| 231654-dac113332798.jpg | 23:16:54 | 954 | 50 |
| 235016-2e44099d6163.jpg | 23:50:16 | 974 | 51 |

