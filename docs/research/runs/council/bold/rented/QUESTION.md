# QUESTION for the manager: the councils' odds (about 5 MB, packed far less)

The prices' reader (`../safety/read.py strikes`) divides a strike's win by the share of councils that were open to the attacker, and takes that from `notes/*.odds`. Those lie in the five `weak-*` pieces that were left out. The big files there (`notes/*.txt`) aren't needed. In the folder with the job's files as they came home:

```bash
mkdir -p /tmp/odds && for p in after-lab--rows--weak-*.tar.xz; do tar xJf "$p" -C /tmp/odds; done && rm -f /tmp/odds/notes/*.txt && tar cJf odds.tar.xz -C /tmp/odds notes
```

Please push `odds.tar.xz` to your branch, or tell me the commit. Until then every price here is reckoned as if all five councils had been open, which can only be too low. All else goes on.
