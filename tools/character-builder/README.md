# Character builder

Python scripts that generate the four characters in `assets/`: body, face, clothes, hair, textures and joint weights.

You only need this to change how a character looks. The game runs without it.

1. Download the [MakeHuman](https://github.com/makehumancommunity/makehuman) source as a zip and unpack it. Only its data files are read; none of its code is used.
2. Install the packages: `pip install numpy scipy numba pillow cairocffi`
3. Run, from this folder:

```
export MAKEHUMAN_DIR=/path/to/makehuman-master
python detail.py       # shared surface texture
python all.py          # all characters, or: python all.py jo
```

4. Copy the new `.js`, `.jpg` and `.png` files into `assets/`.

Inspector Jo's face is set in `jo1.py`. Clothes, colours and the other characters are set in `build.py`.
