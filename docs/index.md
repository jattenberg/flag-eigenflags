---
title: "Eigenflags: A Principal Component Tour of the 2026 World Cup"
description: "What happens when you run the eigenfaces recipe on the flags of all 48 World Cup nations — and what it teaches about PCA, low-rank structure, and importance weighting."
---

*What happens when you run the classic eigenfaces recipe on the flags of all 48 FIFA World Cup 2026 nations? You get a surprisingly good lesson in PCA, low-rank structure, and importance weighting — plus a map of flag space that rediscovers a century of vexillological history without being told any of it.*

All code, data, and figures are in the [flag-eigenflags repository](https://github.com/jattenberg/flag-eigenflags). Every figure below regenerates from a single script.

---

## From eigenfaces to eigenflags

In 1987, Sirovich and Kirby showed that human faces, treated as raw pixel vectors, live near a surprisingly low-dimensional linear subspace [1]. Turk and Pentland turned that observation into *eigenfaces*, one of the first practical face recognition systems and still a staple of ML curricula [2]. The recipe is disarmingly simple:

1. Represent each image as a flattened pixel vector.
2. Subtract the mean image.
3. Run principal component analysis (PCA) [3, 4].
4. Reshape the principal components back into images and look at them.

Faces work because they are *aligned*: eyes, nose, and mouth sit in roughly the same pixels across photos. National flags are even better aligned — they are rectangles by construction, designed from a shared visual grammar of stripes, crosses, cantons, and disks. That makes them an unusually clean dataset for teaching what PCA actually does to images.

So: take the 48 nations qualified for the 2026 men's World Cup, download each flag from [flagcdn.com](https://flagcdn.com), resize to 64×96 RGB, and flatten. Each flag becomes an 18,432-dimensional pixel vector, and the whole dataset is a 48 × 18,432 matrix. PCA on that matrix yields *eigenflags*.

## What the components look like

![Mean flag and top 16 eigenflags for the 48 World Cup 2026 nations](assets/eigenflags.png)

The top-left panel is the mean flag — a muted red-white haze with a faint central emblem, which is exactly what you would expect from averaging a corpus dominated by red, white, and blue banners with center-weighted devices. Each subsequent panel is a principal component reshaped into an image. Because components are signed, they are rendered with zero mapped to mid-gray: bright regions add color along that axis, dark regions subtract it.

You can read the design grammar of world flags directly off the components:

- **PC1 (18.4% of variance)** separates minimal, white-field designs from dense, saturated ones. The most positive scorers are Japan, South Korea, and England; the most negative are Portugal, Tunisia, and Switzerland — heavily red flags with strong central charges.
- **PC2 (14.1%)** is roughly a light-top-versus-dark-bottom axis: Canada, England, and Japan at one extreme; Jordan, Cape Verde, and New Zealand (dark fields, bottom-weighted designs) at the other.
- **PC3** picks up horizontal tribands (Croatia, Austria, Egypt at one end; Curaçao, Saudi Arabia, Cape Verde at the other), and **PC4** contrasts vertical tricolors (France, Mexico, Algeria) against horizontally banded designs (Qatar, Germany, Turkey).

None of this was supervised. Stripes, crosses, and disks fall out of the eigendecomposition because they are the dominant directions of pixel covariance across real flags.

## How much structure is there?

![Scree plot: per-component and cumulative variance explained](assets/scree.png)

Flags are extremely low-rank as images go. Four components explain **52.7%** of total pixel variance; sixteen explain **87.0%**; the 90% threshold is crossed at **k = 19** of a possible 47. For comparison, face datasets typically need on the order of 50–100 components for similar reconstruction quality [2]. Flags are designed to be recognizable at a distance from a small vocabulary of geometric elements, and the spectrum quantifies exactly that.

The Eckart–Young theorem [5] says the top-k PCA reconstruction is the best possible rank-k approximation in the least-squares sense, which we can watch happen flag by flag:

![Reconstruction of Japan, Brazil, USA, and Croatia from top-k components](assets/reconstruction.png)

Japan — one disk on a white field — is essentially recovered by k = 8. Brazil's diamond needs around 16 components. The United States is the stress test: 13 stripes and a star field are high-spatial-frequency detail that the leading (low-frequency) components cannot express, so the stripes only sharpen near k = 32. This is the image-domain version of a familiar rule: PCA concentrates on smooth, global structure first, and fine detail lives in the tail of the spectrum.

## A map of flag space

Projecting each flag onto its first two principal component scores gives a 2-D atlas:

![48 flags scattered in PC1–PC2 score space](assets/pc_scatter.png)

The clusters are legible without labels. The white-field minimalists (Japan, South Korea, England) occupy the far right. The red-and-white Central European family (Switzerland, Austria, Turkey, Tunisia, Portugal) packs the upper left. The Union Jack ensigns of Australia and New Zealand sit nearly on top of each other in the lower middle, next to the dark-field designs of Bosnia and Herzegovina and South Africa. Canada floats alone at the top — there is no other flag in the tournament that is mostly white with that much red concentrated in vertical bars.

## PCA rediscovers vexillological families

If flags near each other in PC-score space share design history, nearest neighbors in that space should recover known flag families. They do:

![Five closest flag pairs in top-10 PC score space](assets/nearest_pairs.png)

| Pair | Distance | The history PCA never saw |
|------|----------|---------------------------|
| Egypt — Iraq | 3.03 | Both descend from the Arab Liberation flag; the red-white-black horizontal triband of the pan-Arab color family |
| Australia — New Zealand | 3.87 | Both are British blue ensigns with the Union Jack canton and Southern Cross stars |
| Colombia — Ecuador | 7.38 | Both derive from the flag of Gran Colombia (Francisco de Miranda's yellow-blue-red tricolor) |
| Netherlands — Paraguay | 10.11 | Independent origins, convergent red-white-blue horizontal tribands |
| Croatia — Paraguay | 11.75 | Same triband with a central device |

The first three pairs are genuine shared lineage; the last two are convergent design. A purely unsupervised decomposition of pixels, on 48 samples, recovers both — a compact demonstration that "distance in an embedding" can encode real-world relatedness, along with the standard caveat that it cannot tell homology from analogy.

## Importance weighting: a champions' prior

The repository also implements **weighted PCA**: each nation's flag can contribute to the decomposition in proportion to historical football success. With `--weight-metric championships` (the default), mass concentrates on the eight title winners through 2026 — Brazil (5), Germany (4), Italy (4)¹, Argentina (3), France (2), Uruguay (2), Spain (2), and England (1). With `--weight-metric games`, weights use all-time finals match wins instead, so long-running near-misses like the Netherlands gain more influence without holding a title.

Mechanically, the weighted fit computes the weighted mean (`sum(w_i * x_i) / sum(w_i)`), then scales each centered row by `sqrt(w_i)` before the SVD — equivalent to eigendecomposition of the weighted covariance matrix, the standard construction for weighted PCA [6]. The CLI exposes five weight transforms (`log`, `sqrt`, `linear`, `one_plus`, `wins`) plus a floor so zero-count nations keep nonzero weight.

The effect is easiest to see in the mean flag:

![Mean flag under each win-weight scheme, from unweighted to raw wins](assets/weighted_means.png)

As winner emphasis increases left to right, a warm gold diamond emerges from the haze — Brazil's five titles pulling the centroid of flag space toward the Bandeira do Brasil. The corresponding eigenflags reorganize too: with raw win weights, the leading components describe variance *among champions* rather than among all 48 entrants.

![Raw-wins weighted eigenflags gallery](assets/eigenflags-wins.png)

Two honest caveats. First, with eight winners the weighted problem is dominated by a handful of samples, so this is an illustration of how sample weights act as a prior on a decomposition — not evidence that flag design predicts football outcomes. Second, weighting changes *what variance means*: comparing the unweighted and weighted galleries side by side is a nice concrete way to internalize that PCA answers a question relative to a distribution, and reweighting the distribution changes the answer.

## Why this is a good teaching dataset

A few properties make flags unusually pedagogically efficient:

- **Perfect alignment for free.** No registration or landmarking step, unlike faces — the preprocessing is one resize.
- **Interpretable components.** Every eigenflag maps onto nameable design elements (triband, cross, canton, disk), so "direction of maximum variance" stops being abstract.
- **Visible low-rank structure.** The scree plot, the Eckart–Young reconstructions, and the k = 19 elbow all tell the same story from different angles.
- **Meaningful embedding distances.** Nearest neighbors recover documented design lineages, giving a ground truth to sanity-check the geometry against.
- **A natural weighting story.** World Cup titles provide an intuitive, slightly absurd importance weight that makes weighted PCA memorable.

And the entire pipeline is ~500 lines of Python on top of scikit-learn [7].

## Reproduce it

```bash
git clone https://github.com/jattenberg/flag-eigenflags
cd flag-eigenflags
uv sync

uv run flag-eigenflags                          # unweighted gallery
uv run flag-eigenflags --win-weight-scheme wins # champions-weighted gallery
uv run flag-eigenflags --win-weight-scheme log --weight-metric games
uv run python scripts/blog_figures.py           # every figure in this post
```

Outputs include the gallery PNG, per-country PC scores, and full variance metadata as JSON.

---

¹ Italy and Germany's titles are counted through 2022; Germany includes West Germany. Italy did not qualify for 2026 and so does not appear in the flag set, but its titles inform the historical context.

## References

1. L. Sirovich and M. Kirby, "Low-dimensional procedure for the characterization of human faces," *Journal of the Optical Society of America A*, 4(3):519–524, 1987. [doi:10.1364/JOSAA.4.000519](https://doi.org/10.1364/JOSAA.4.000519)
2. M. Turk and A. Pentland, "Eigenfaces for recognition," *Journal of Cognitive Neuroscience*, 3(1):71–86, 1991. [doi:10.1162/jocn.1991.3.1.71](https://doi.org/10.1162/jocn.1991.3.1.71)
3. K. Pearson, "On lines and planes of closest fit to systems of points in space," *Philosophical Magazine*, 2(11):559–572, 1901. [doi:10.1080/14786440109462720](https://doi.org/10.1080/14786440109462720)
4. H. Hotelling, "Analysis of a complex of statistical variables into principal components," *Journal of Educational Psychology*, 24(6):417–441, 1933. [doi:10.1037/h0071325](https://doi.org/10.1037/h0071325)
5. C. Eckart and G. Young, "The approximation of one matrix by another of lower rank," *Psychometrika*, 1(3):211–218, 1936. [doi:10.1007/BF02288367](https://doi.org/10.1007/BF02288367)
6. L. Delchambre, "Weighted principal component analysis: a weighted covariance eigendecomposition approach," *Monthly Notices of the Royal Astronomical Society*, 446(4):3545–3555, 2014. [doi:10.1093/mnras/stu2219](https://doi.org/10.1093/mnras/stu2219)
7. F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, 12:2825–2830, 2011. [jmlr.org/papers/v12/pedregosa11a](https://jmlr.org/papers/v12/pedregosa11a.html)

See also I. T. Jolliffe and J. Cadima, "Principal component analysis: a review and recent developments," *Philosophical Transactions of the Royal Society A*, 374:20150202, 2016. [doi:10.1098/rsta.2015.0202](https://doi.org/10.1098/rsta.2015.0202)

*Flag images courtesy of [flagcdn.com](https://flagcdn.com). Code released under the MIT license.*
