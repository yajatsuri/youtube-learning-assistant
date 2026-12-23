# Caption errors (sample: Lectures 4, 7 and 10)

Found by reading the text of the three SRT files, **not by listening**. "Likely said" is
inferred from context, and confidence says how sure that inference is. The list is not
complete: a wrong word that still reads sensibly cannot be caught this way.

To check a row, open the video at that time and listen.

## Lecture 4: Hashing

| Time | Captioned | Likely said | Confidence | Heard |
|---|---|---|---|---|
| [18:38](https://youtu.be/Nu8YGneFCWE?t=1118), [20:05](https://youtu.be/Nu8YGneFCWE?t=1205), [22:09](https://youtu.be/Nu8YGneFCWE?t=1329), [28:53](https://youtu.be/Nu8YGneFCWE?t=1733) | direct accessory / direct access road off / direct this array | direct access array | high | |
| [22:22](https://youtu.be/Nu8YGneFCWE?t=1342), [35:18](https://youtu.be/Nu8YGneFCWE?t=2118) | kids | keys | high | |
| [22:04](https://youtu.be/Nu8YGneFCWE?t=1324) | number of dresses | number of addresses | high | |
| [26:40](https://youtu.be/Nu8YGneFCWE?t=1600) | can't be objective | can't be injective | high | |
| [41:34](https://youtu.be/Nu8YGneFCWE?t=2494), [45:44](https://youtu.be/Nu8YGneFCWE?t=2744) | has family | hash family | high | |
| [44:58](https://youtu.be/Nu8YGneFCWE?t=2698) | our change | our chains | high | |
| [36:26](https://youtu.be/Nu8YGneFCWE?t=2186) | chain links | chain lengths | medium | |
| [41:10](https://youtu.be/Nu8YGneFCWE?t=2470) | habk | h_ab(k), the hash function with parameters a and b | medium | |
| [49:37](https://youtu.be/Nu8YGneFCWE?t=2977) | xhi is hj | h(k_i) equals h(k_j) | medium | |
| [18:25](https://youtu.be/Nu8YGneFCWE?t=1105) | the tire space | the entire space | high | |
| [04:42](https://youtu.be/Nu8YGneFCWE?t=282), [32:42](https://youtu.be/Nu8YGneFCWE?t=1962) | saw (these things / them) | store | high | |
| [29:01](https://youtu.be/Nu8YGneFCWE?t=1741) | replace a linked list | place a linked list | medium | |
| [06:38](https://youtu.be/Nu8YGneFCWE?t=398) | comparitors | comparators | high | |

## Lecture 7: Binary Trees, Part 2: AVL

| Time | Captioned | Likely said | Confidence | Heard |
|---|---|---|---|---|
| [17:32](https://youtu.be/U1JYwHcFfso?t=1052) | substrate property | subtree property | high | |
| [18:20](https://youtu.be/U1JYwHcFfso?t=1100) | two editions | two additions | high | |
| [42:48](https://youtu.be/U1JYwHcFfso?t=2568) | high balance property | height balance property | high | |
| [46:51](https://youtu.be/U1JYwHcFfso?t=2811) | long n | log n | high | |
| [11:21](https://youtu.be/U1JYwHcFfso?t=681) | subtree at of node.left | subtree_at(node.left, i) | high | |
| [42:27](https://youtu.be/U1JYwHcFfso?t=2547) | not domain magic | not Demaine magic (a joke on the lecturer's name) | low | |
| [37:58](https://youtu.be/U1JYwHcFfso?t=2278) | dissenting rightward arrow | unclear | low | |
| [49:51](https://youtu.be/U1JYwHcFfso?t=2991) | riding the heights | writing the heights | medium | |

## Lecture 10: Depth-First Search

| Time | Captioned | Likely said | Confidence | Heard |
|---|---|---|---|---|
| [18:41](https://youtu.be/IBfWDYSffUU?t=1121), [29:30](https://youtu.be/IBfWDYSffUU?t=1770), [30:40](https://youtu.be/IBfWDYSffUU?t=1840), [45:22](https://youtu.be/IBfWDYSffUU?t=2722) | DGS | DFS | high | |
| [20:35](https://youtu.be/IBfWDYSffUU?t=1235) | depth-first research | depth-first search | high | |
| [31:43](https://youtu.be/IBfWDYSffUU?t=1903) | connecting component | connected component | high | |
| [40:25](https://youtu.be/IBfWDYSffUU?t=2425) | v's parent is l when I get to you | v's parent is null/None when I get to u | low | |
| [45:46](https://youtu.be/IBfWDYSffUU?t=2746) | edge the points | edge that points | high | |

## Patterns that matter for retrieval

- **Core terms are sometimes wrong** (direct access array, keys, DFS, subtree property). Keyword
  search would miss those spots. How much embeddings suffer is untested.
- **Math and code are written as spoken** ("2 to the w", "n plus 1", "Nh minus 2"), so a
  question written in notation may not match.
- **Board references** ("this guy", "over here") carry no meaning without the video.
- **Noise:** speaker labels, [INAUDIBLE] and sound tags such as [SQUEAKING].

## Decision

Store captions unchanged. Do not add corrections until the Phase 4 evaluation shows that
these errors cause retrieval misses.

Captions: MIT OpenCourseWare, 6.006 Spring 2020, CC BY-NC-SA 4.0.
