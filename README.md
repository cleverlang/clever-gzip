# clever-gzip

Decode a single [gzip member](https://www.rfc-editor.org/rfc/rfc1952) in CleverLang.
The decoder checks header flags, the optional header CRC, the data CRC and the
uncompressed size. It rejects concatenated members and any trailing bytes.
The DEFLATE decoder comes from the Clever PNG implementation.

## Use the library

Run `clever-pkg add gzip` in your project. The package is available as
[gzip 0.2.0](https://pkg.cleverlang.org/pkg/gzip).

```clever
import gzip.*

fun decode(dst: &mut Bytes, src: &Bytes, workspace: &mut Bytes): Bool {
  val result = gunzip(dst, src, workspace)
  !gzipIsError(result)
}
```

Allocate the workspace once with `Bytes.zeros(gzipWorkspaceSize())`. Check
`gzipSize(src)` against your output limit before allocating the destination.
The trailer reports the original size modulo 2³² and is untrusted. On error,
inspect `gzipErrorCode(result)` and discard the output.

## Build and benchmark

Install [CleverLang 0.2.3](https://github.com/cleverlang/cleverlang/releases/tag/v0.2.3)
and Clang. From the repository root, run

```sh
mkdir -p out
clever c tests/run/main.clvr --exe -o out/gzt
python3 tests/benchmark.py out/gzt
```

On Apple M5 Max, the median was **22 ms** over 11 measured trials after one
warmup. Python 3.15.2 generated one million CSV rows and compressed them with
gzip level 6. Input size was 4,963,954 bytes and output size was 46,000,000 bytes.
The timer includes allocating output and workspace, decompression and checksum
validation. It excludes file I/O, process startup, fixture generation and the
byte comparison. The timer truncates to whole milliseconds.

The [benchmark](tests/benchmark.py) checks every decoded byte, then verifies
that the test program rejects an incorrect CRC. Individual times in milliseconds
were 20, 20, 26, 24, 25, 22, 20, 21, 22, 22 and 25.

## License

[Apache 2.0 with LLVM Exceptions](LICENSE). See [NOTICE](NOTICE).
