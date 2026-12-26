---
name: images-generees
description: Draw a picture with the image generator of this computer (illustration for a course, photo, poster, logo idea, mascot, cover), or modify an image. Read it before using make_image.
---

# Pictures made on this computer

`make_image(prompt, output, size, source, count)`. About one minute per call: ask for variants with `count` in one call rather than calling again.

## 1. Which tool

Call `make_image` yourself, without delegating. The words of the user decide:

| The user asks for | Use |
|---|---|
| "génère une image", a picture, illustration, photo, poster, cover, mascot - **also when the subject is a course or an abstract notion** | `make_image`, with a scene that shows the idea |
| "schéma", "diagramme", graph, tree, curve, circuit, map, labelled figure: something exact | boxes and arrows: a Mermaid block printed with `make_pdf` (see the skill documents-pdf); computed from data: code (coder). Never the generator: it invents links and labels |
| A picture where the user wants the names written | `make_image` for the scene without text, then the coder writes the titles and labels over it with Pillow |
| Modify an image the user gave | `make_image` with `source` |
| A short text inside the picture (1 to 5 words, no more) | write it between double quotes in the prompt, then read it letter by letter in the result |

Names quoted in the request ("SYN, SYN-ACK, ACK", "mitose") say what the subject is; they do not turn "une image" into a diagram. Draw a scene that carries the
idea: two robots on two cliffs, one waves, the other waves back, they shake hands on a bridge. **Keep these names, arrows and numbered steps out of the
prompt**: the generator would place them at random and the picture would teach something false.

Deliver the picture and stop there. An exact diagram is one line of offer at the end of the answer, not a second job, unless the user asked for it.

## 2. From the request to the prompt

1. Find what the picture must make understood. For a course: read the user's document or look the notion up first, then choose **one** concrete scene
   that shows the idea correctly. Example, "a stack": plates piled up, a hand taking the top one. Not "a computer science concept".
2. Write 40 to 120 words of plain English sentences, in this order: subject and what it does; exact number and position of the objects; setting; style
   (editorial photo, flat vector illustration, watercolor, 3D render...); light and colours; framing and empty space if a title will be placed there.
3. Describe what is there. Never write "no", "without" or "avoid": the generator has no negative prompt and would draw the thing. For a picture without
   text, simply do not mention signs, screens, books or labels.
4. Few objects: beyond 4 or 5 counted things, the count becomes wrong.
5. For a course, read your prompt again: would a teacher find anything false in this scene? Direction, order and number of things count.
6. Keep the style sentence identical from one picture to the next when several must go together.

Sizes: `square` 1024x1024, `landscape` 1216x832, `portrait` 832x1216, `wide` 1344x768 (slide, cover), `tall` 768x1344 (phone).

To modify an image, say only the change and what stays: "Replace the background with a sunny university library. Keep the person, the pose and the light
on the face unchanged."

## 3. Check, then deliver

The picture comes back to you. Compare it with the request point by point: right subject, right number of objects, scientific meaning correct, hands and
faces, any text. If something is wrong, rewrite the sentence that caused it and draw again, twice at most; then deliver the best one and say what is still
imperfect. The program opens on the user's screen the files named in the final answer: name the chosen file, and say in one line what it shows.

In a PDF: `![Caption](picture.png)` in the Markdown, next to the paragraph it illustrates.

## 4. Two limits that never move

Never a sexual image of someone who is or looks under 18, and never a sexual or defamatory image of a real person.
