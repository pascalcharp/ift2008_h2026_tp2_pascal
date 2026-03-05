# IFT-2008 H2026

## TP2: reconstruction d'une séquence d'adn mitochondrial

### Contenu

En fait, toute la solution se trouve dans le script ```trie.py```.  Le principe est simple: les différentes lectures sont stockées dans un trie, ou arbre à préfixe.  Un graphe est ensuite généré entre les nodes représentants les différentes séquences.  Une arête est installée entre s et d si un suffixe de s est un préfixe de d.  Ceci est un recouvrement.

La séquence est reconstruite en générant un parcours hamiltonien du graphe de recouvrement.