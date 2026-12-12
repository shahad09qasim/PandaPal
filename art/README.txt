PUT YOUR CAT DRAWINGS HERE
==========================

Name every picture  <state>_<number>.png  starting from 1:

    idle_1.png   idle_2.png   ...     awake, waiting for us to start
    study_1.png  study_2.png  ...     studying with us
    sleep_1.png  sleep_2.png  ...     napping during the break
    play_1.png   play_2.png   ...     playing with the yarn ball in the break
    angry_1.png  angry_2.png  ...     the break is over and we are late
    happy_1.png  happy_2.png  ...     we finished everything

- Every state needs at least 1 picture (more pictures = a longer animation).
  The pictures of a state play in order, again and again.
- All pictures should have the same size (the template ones are 200 x 200).
- Use a TRANSPARENT background and hard edges (turn anti-aliasing OFF).
  Soft/blurry edges can show a pink outline in the see-through window.
- Do not use the color #ff00ff (pink) in the drawings.
- To change how fast a state plays, edit FRAME_TIME in cat_sprite.py.
- The folder "art_template" has the current shape-cat as PNG frames.
  Draw over them to get the right size and names.

As soon as art/idle_1.png exists, main.py uses your drawings
instead of the shape cat.
