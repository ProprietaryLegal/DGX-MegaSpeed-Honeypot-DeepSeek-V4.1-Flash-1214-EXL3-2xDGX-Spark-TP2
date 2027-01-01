# DGX Megaspeed Honeypot: DeepSeek V4.1 Flash on two DGX Sparks

![DGX Megaspeed Honeypot, DeepSeek V4.1 Flash on two DGX Sparks: it reads a 128K prompt at 5,561 tokens a second, writes 98 on code in one chat and 179.5 in eight, and has 77.2 points on SparkModelBench](docs/img/banner.png)

Built by [PLI Labs](https://proprietarylegal.com/labs.html) · [proprietarylegal.com](https://proprietarylegal.com)

DeepSeek-V4.1-Flash-1214 served from two NVIDIA DGX Sparks. The base is [MiaAI-Lab's two-Spark recipe](https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks) and its engine, [TensorFold](https://github.com/ashhart/TensorFold). This repository holds what we put on top: sixty-three engine patches, settings, scripts from a fresh clone to a running server, tests, and every result, also of what did not work.

**This is not the full model.** The weights are [Plus-Ten's EXL3 at 2.8 bits](https://huggingface.co/Plus-Ten/DeepSeek-V4.1-Flash-1214-EXL3-2.8bpw), prompts are read in 8 bits, and while a reply is written each token uses its strongest experts only. [What differs, and how to turn it off](docs/details.md#what-differs).

<a id="building-and-running"></a>
## Run it

You need two DGX Sparks joined by one QSFP cable, driver 580 or newer, Docker with NVIDIA's container toolkit, a login by SSH from the first Spark to the second without a password, and 780 GB of free drive space on the first and 460 GB on the second. On the first Spark:

```bash
git clone https://github.com/ProprietaryLegal/DGX-MegaSpeed-Honeypot-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2 megaspeed && cd megaspeed
read -r -p 'SSH login for the second Spark (user@host): ' worker
scripts/all.sh "$worker"
```

It downloads 407 GB, checks every file, builds, starts and serves on port 8888 of the first Spark. It stops at the first thing that is missing and says what to do. [Each step and what to know](docs/details.md#building-and-running).

<a id="sparkmodelbench"></a>
## Speed

| | Tokens a second |
|---|---:|
| Reads a prompt of 8K | 4,833 |
| Reads a prompt of 128K | 5,561 |
| Writes code, one chat | 98.4 |
| Writes prose, one chat | 65.0 |
| Eight requests at once, reading and waiting included | 179.5 |

Measured by [SparkModelBench](https://github.com/Enntity/sparkmodelbench), December 24, 2026. SparkIndex **77.2**, [on their board](https://enntity.github.io/sparkmodelbench/?run=deepseek-v41-flash-1214-pli-labs-megaspeed-honeypot-tp2). They mark the entry yellow: on short texts its loss is 0.0197 above their reference, their tolerance is 0.015. [The run](docs/details.md#sparkmodelbench) · [long legal texts, several replies, follow-ups](docs/details.md#speed).

<a id="what-it-costs-in-accuracy"></a>[What the smaller weights and the 8-bit reading cost in accuracy](docs/details.md#what-it-costs-in-accuracy).

## Good to know

- The download of the weights, the build, start and stop by these scripts ran on [sambouli](https://github.com/sambouli)'s two Sparks, not on ours. [The report](https://github.com/ProprietaryLegal/DGX-MegaSpeed-Honeypot-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2/pull/2).
- The build makes the weights folder of the second Spark an exact copy of the first's. The scripts stop if it holds other files; the recipe's own `prepare.sh` does not.
- Port 8888 is open to your network without a key. `API_KEY=1` in `recipe/scripts/local.sh` makes one.
- Hours of mixed load are not in these figures.

## More

[Details](docs/details.md) · [The patches](patches/engine/README.md) · [The weights](weights/README.md) · [A third machine's memory](memory-service/README.md) · [Benches and checks](tools/README.md) · Results of [December 23](RESULTS.md), [December 24](RESULTS-2026-12-24.md) and [its evening](RESULTS-2026-12-24-evening.md)

## Credits and licence

Apache-2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)). The patches quote TensorFold and the recipe, which keep their authors' copyright under the same licence. Thanks to ashhart, MiaAI-Lab, Plus-Ten, jayleaton, npushkarev, hackenschere and all others: who wrote what is in [CREDITS.md](CREDITS.md).
