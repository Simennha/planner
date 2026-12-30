#!/bin/sh
set -e
B=https://uvzfpmkpmbllqqbctvzh.supabase.co/storage/v1/object/public/kilde/v21
mkdir -p public/en public/pc
curl -fsS -o public/index.html $B/index.html
curl -fsS -o public/app.js $B/app.js
curl -fsS -o public/en/index.html $B/en/index.html
curl -fsS -o public/en/app.js $B/en/app.js
curl -fsS -o public/manifest.webmanifest $B/manifest.webmanifest
curl -fsS -o public/ikon-192.png $B/ikon-192.png
curl -fsS -o public/ikon-512.png $B/ikon-512.png
curl -fsS -o public/apple-touch-icon.png $B/apple-touch-icon.png
curl -fsS -o public/forside.png $B/forside.png
curl -fsS -o public/forside-en.png $B/forside-en.png
curl -fsS -o public/sw.js $B/sw.js
curl -fsS -o public/pc/index.html $B/pc/index.html
curl -fsS -o public/pc.js $B/pc.js
curl -fsS -o public/pc-modell.js $B/pc-modell.js
curl -fsS -o public/pc.webmanifest $B/pc.webmanifest
cat > sum.txt <<'E'
7d67e1edc56ad64950576d056888bfca619729c073dd8165634fe5108668fc59  public/index.html
c127f25f79ed98a4144e2b766be68be686b35d30bee5eb280e72fa5cd60acd6d  public/app.js
78062c296be765d1e8d9a77fafc54a864e5a27f6494c70d603f2b8932eefb960  public/en/index.html
e543143dea43524ceb01e4592e38c26a5a2930e114dfaba518e8b8cfb191653b  public/en/app.js
cbc93e50b748feac8880608069f9ecca1379ac56b6eb33260fe91a23c403f447  public/manifest.webmanifest
c5809061294e5bb8fe706c6ccab54f3178073540954dd17f45623e53d5b1ae8d  public/ikon-192.png
a8389ed998dffcfdb1104a1ed6a9266e1b5259628dde13515f84e5541f9d8ba0  public/ikon-512.png
379cd2cece871d5729e3a26a12b8a9dc8e10aac1fad9e90ef6b3f2b90acb05ea  public/apple-touch-icon.png
35c56fbb60c916c1e1a8f5f54e1c0fefa643f944fc3ec8b4f4047d0318eb398f  public/forside.png
2821f2a79c01f58f3e1fd9222c75dda211bda979a3156d959b8c6ac317a6bb3b  public/forside-en.png
d432e1672a88d403f5e41d8674e856cf4be0e173b4856f7d608951007cd49f2c  public/sw.js
f1fc1053805dcb848ed8e2dedd44ad9162bfe78eb72a7357db8ced2300e893c9  public/pc/index.html
0c8865e843693b993d4a12e2c1ce70ecb73cca8a1aeccc877390ed09c27fbbde  public/pc.js
7ae65b6304d2496778f942737c7b1c02c5de2d894f35ed46055478b0e7aa35b1  public/pc-modell.js
c1c5d1f3fd327af7e9945dc1cebd7e64a8bea634564bd5641db33d1b9ce05f07  public/pc.webmanifest
E
sha256sum -c sum.txt
