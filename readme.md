# Santa-clocked-in
This christmas, I'd like to clock-in to my new project on displays & touchscreens, while I learn I might as well build my own animation.  
 Pixelaroma for my custom pixel art(yes I can sketch, with pixels, it makes it easier and adds a fun touch)+ platform io+[ESP32-S3-Touch-LCD-4.3B](https://docs.waveshare.com/ESP32-S3-Touch-LCD-4.3B), board isn't intentional choice but my only option for this project.

**Needs USB-C power (a charger or power bank)**

![The Christmas scene running on the display](docs/demo.gif)

<details>

<summary>How to extend?</summary>

Use Pixelorama, the board needs PNGs.  
Layers: each layer has one single thing painted on it, and it is see through everywhere else:  
wall --> snowy view --> window frame --> tree --> girl --> desktop and laptop(front)  
The layers will let you change the tree without repainting the wall behind it, and the order decides what covers what. Each layer is a full 200x120 size, with object painted where it should appear.  
Pixelaroma exports a .pxo and .png(goes into /holiday_scene_layers)  
### Adding a still prop, such as a gift box  
1. Make a 200×120 project with a transparent background.
2. Import background_flat.png as the bottom layer, as a guide for placement.
3. Add a new layer and paint the gift on it.
4. Hide the guide layer, then export at 100% size as gift.png into holiday_scene_layers.
5. In tools/convert_assets.py, add "gift" to the LAYERS list. Its position sets what it's in front of, so put it after "04_tree" to place it in front of the tree.
6. Run python tools/convert_assets.py, then click → (Upload).  
If the prop covers part of the window, the snow falls behind it automatically.  
To change something that's already there, open its PNG, paint, export over the same filename, then do step 6. 

### Adding a moving prop, such as a cat flicking its tail
1. Paint each pose a frame in pixelaroma's timeline. Layer stack things in space; frames are moments in frame.
2. Export it as spritesheet in one row, name it like `cat_sheet_4frames.png`. The Py converter reads the frmae count from the name.
3. Add it to the `SPRITES` list in the converter: `"cat":"cat_sheet_4frames"`,
4. Add one line in scenereader in `src/scene.cpp`: drawSprite(canvas, cat_sprite, tick / 4 % 4); The first 4 is the speed (higher is slower), and the last 4 is the number of frames.
5. convert and upload as before.
</details>