---
name: unclecore
description: >
  Make Unclecore images, also called Photoshop-core. Chaotic amateur
  Photoshop collages from 2012, with giant mismatched photo cutouts,
  conspiracy clip art, red circles, jagged edges, and JPEG damage. Use
  for Midjourney or other image prompts that should look like an uncle's
  Facebook post, a chain email, a conspiracy thumbnail, or absolute
  garbage on purpose.
---

# Unclecore

Unclecore is a bad Photoshop collage with good casting.

The image should look like somebody found nine pictures on Google Images,
cut them out with the magic wand, and pasted every one in. Nobody fixed
the lighting. Nobody checked the scale. One pigeon got circled in red
for reasons we will never know.

Do not ask for surreal art. Surreal art has taste. Ask for a person, a
year, and a pile of specific things they should not have combined.

## The reference prompt

Lyra, `@_lyraaaa_`, posted this Midjourney prompt on 2026-12-10:

```text
chaotic photoshop collage made by an uncle in 2012, the Statue of Liberty
riding a woolly mammoth, a pyramid in the middle of a Walmart parking
lot, an angel with a machine gun, a crop circle shaped like a QR code,
a flying saucer abducting a cow and a minivan, a giant Albert Einstein
peeking over the horizon, comic book explosion clipart, red circle
around a pigeon, low resolution jpeg, jagged cutout edges
--v 9.0 --s 0 --raw
```

It works because almost every phrase does a different job. There is no
story to follow. There is a huge mammoth to read first, then a new dumb
discovery in every part of the frame.

## Prompt formula

```text
chaotic photoshop collage made by [amateur] in [year],
[huge hero doing an impossible thing],
[landmark in a mundane place],
[sacred or historical figure with the wrong job],
[conspiracy object with a modern twist],
[vehicle or animal at the wrong scale],
[giant head or creature peeking over the horizon],
[cheap clip art effect],
[red circle or arrow around something unimportant],
low resolution jpeg, jagged cutout edges --s 0 --raw
```

Use seven to nine things. Five leaves empty air. Twelve turns into soup,
and the model starts dropping the good ones.

Put the hero first. The Statue of Liberty riding a mammoth gives the
picture one big readable silhouette. Everything after that can be
nonsense because the viewer already knows where to look.

Put the place second. A pyramid in a Walmart parking lot is funnier
than a pyramid and a parking lot in the same list. The wrong relationship
is the joke.

## Name a fake author

"Made by an uncle in 2012" carries most of the style. It tells the model
who made it, what software they probably used, how much restraint they
had, and what kind of pictures they found online.

Swap the author to change the flavor:

- `chaotic photoshop collage made by an uncle in 2012`
- `Facebook image posted by a dad in 2011`
- `conspiracy YouTube thumbnail made in 2013`
- `forum signature banner made by a teenager in 2007`
- `church newsletter collage made by a volunteer in 2009`
- `local car dealership advertisement photoshopped in 2010`
- `chain email image forwarded in 2008`
- `DeviantArt photomanipulation by a 14 year old in 2009`

Pick one. Stacking three fake authors makes the model average them into
generic internet art.

## Cast things that should not meet

Each item needs a concrete noun and a wrong verb, place, job, or size.

Good:

- `the Statue of Liberty riding a woolly mammoth`
- `a pyramid in the middle of a Walmart parking lot`
- `an angel with a machine gun`
- `a crop circle shaped like a QR code`
- `a flying saucer abducting a cow and a minivan`
- `a giant Albert Einstein peeking over the horizon`
- `red circle around a pigeon`

Weak:

- `history, religion, aliens, technology, animals, America`
- `many surreal and random objects`
- `a dreamlike scene about modern society`
- `chaotic energy, visual storytelling, dynamic composition`

The model cannot paste "modern society" into a parking lot. It can paste
a minivan.

Mix source material on purpose. The reference has a color animal photo,
a black and white Einstein portrait, an aerial parking lot, a cartoon
cow, comic book explosion clip art, and a hand drawn red circle. That
mismatch is the medium. If every piece looks like the same photo shoot,
you made fantasy concept art by accident.

Include one mundane thing and treat it like evidence. A pigeon, shopping
cart, traffic cone, minivan, garden hose, or rotisserie chicken. Circle
it in red. Add a red arrow if the picture needs more conspiracy.

Useful ingredient piles:

- Landmarks: pyramid, Eiffel Tower, Mount Rushmore, Stonehenge, a
  lighthouse, the moon, a volcano.
- Mundane places: Walmart parking lot, HOA suburb, Bass Pro Shops,
  school cafeteria, car wash, county fair, cul-de-sac, Costco.
- Animals: mammoth, raccoon, cow, pigeon, bald eagle, shark, horse,
  Boston terrier, giant frog.
- Authority figures: Einstein, a founding father, an angel, a wizard,
  a mall Santa, a very serious local sheriff.
- Conspiracy junk: flying saucer, crop circle, QR code, Bigfoot, a
  portal, chemtrails, a second moon, a government drone.
- Cheap effects: comic book explosion clip art, lens flare, lightning
  clip art, gold sparkles, flames on a car, a rainbow gradient.
- Annotations: red circle, red arrow, yellow highlighter, circle around
  one window, question mark clip art.

Brands and famous faces hit harder because the model knows exactly what
they look like. For a commercial post, swap in a generic big box store,
a famous scientist, or your own characters.

## Turn off the model's taste

For Midjourney, start with:

```text
--s 0 --raw
```

`--s 0` removes stylize. `--raw` tells Midjourney to stop helping.
Without them, it will color grade the mammoth, fix the perspective, and
turn an uncle's Facebook post into a movie poster.

Add the current version flag only when you know which version you want.
The reference used `--v 9.0`. It had no aspect ratio flag and no chaos
flag. The chaos belongs in the shopping list. `--chaos` mostly makes
the grid less predictable, which is not the same thing.

End the prompt with the damage:

```text
low resolution jpeg, jagged cutout edges
```

Other useful defects are `mismatched lighting`, `bad magic wand cutouts`,
`white fringe around the cutouts`, `different image resolutions`,
`oversaturated colors`, `visible compression artifacts`, and
`clip art with a white background`. Use two or three. A long defect list
starts eating space from the mammoth.

Never add `masterpiece`, `cinematic`, `dreamlike`, `painterly`,
`highly detailed`, `beautiful composition`, `Dada collage`,
`surrealist art`, or `mixed media artwork`. Those words hire a gallery
artist and fire the uncle.

## Other image models

Models that like sentences need the anti polish rules spelled out:

```text
Make a chaotic Photoshop collage that looks made by an uncle in 2012.
[Your seven to nine specific things.] Every object should look pasted in
from a different Google Images result. Keep the mismatched lighting,
perspective, resolution, and scale. Jagged magic wand cutout edges,
cheap clip art, low resolution JPEG artifacts. Do not blend it into one
realistic scene. Do not use one color grade. Do not make it painterly,
cinematic, tasteful, or well designed. No caption and no readable text.
```

Avoid text unless bad text is the joke. Store signs and license plates
can survive a little garbling. A big headline usually gives the model a
chance to become a poster designer.

Do not direct every coordinate. "Huge mammoth in the foreground" helps.
A paragraph assigning each object to a quadrant usually makes the result
stiff, and half the models ignore it anyway. Direct the hero, then let
the uncle cook.

## Pick and damage the result

Generate a grid and pick for readability first:

1. The hero reads at thumbnail size.
2. At least five discoveries survive.
3. The pieces still look pasted in.
4. One stupid small thing has been circled or highlighted.
5. No empty sky or parking lot is taking up half the picture.

Reroll before you add more words. Missing objects usually mean the list
is too long. Move the missing thing earlier or cut the weakest thing.

If the winner is too clean, shrink it and save it as a JPEG around
quality 55 to 70. One trip is enough. You want a Facebook image from
2012, not a brown smear.

## Fixes

- Too pretty: add `--s 0 --raw`, delete every art word, and name an older
  amateur.
- Too coherent: change the place, break the scale, and add clip art plus
  a red circle.
- Too random to read: cut the list to six or seven and make the first
  thing huge.
- Empty corners: add a giant head over the horizon, a flying vehicle, or
  an explosion. One of those, not all three every time.
- Everything matches: ask for different image resolutions, a black and
  white portrait, cartoon clip art, and mismatched lighting.
- The model made a painting: say `photoshop collage`, `Google Images
  cutouts`, and `stock photos`. Delete `illustration` and `artwork`.
- The joke needs explaining: replace the concept with a physical thing.
  A raccoon driving a forklift needs no artist statement.

## Examples

Suburb:

```text
chaotic photoshop collage made by an uncle in 2012, a raccoon driving a
forklift through an HOA suburb, Stonehenge in a cul-de-sac, a giant mall
Santa peeking over the roofs, a flying saucer abducting a hot tub, a bald
eagle carrying a rotisserie chicken, lightning clipart, red circle around
one traffic cone, low resolution jpeg, jagged cutout edges --s 0 --raw
```

County fair:

```text
conspiracy YouTube thumbnail made in 2013, a giant frog winning a county
fair tractor pull, the Eiffel Tower behind the corn dog stand, Bigfoot
operating a Ferris wheel, a crop circle shaped like a wifi symbol, a cow
with angel wings, comic book explosion clipart, red arrow pointing at a
shopping cart, mismatched lighting, low resolution jpeg --s 0 --raw
```

Your own game works too. Use the real cast and let the collage be an
obvious shitpost, not a fake screenshot:

```text
chaotic photoshop collage made by an uncle in 2012, a Boston terrier
riding a black bear through a logging town, a fire tower in the middle of
a lake, a giant survey laser abducting a cow, a pyramid behind the farm,
a map shaped like a crop circle, ducks with angel wings, comic book
explosion clipart, red circle around one traffic cone, low resolution
jpeg, jagged cutout edges --s 0 --raw
```

The test is simple. If it looks like an artist made it, start over. If it
looks like an uncle found something out, post it.
