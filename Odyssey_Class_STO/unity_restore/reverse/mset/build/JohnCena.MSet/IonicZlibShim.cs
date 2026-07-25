// Minimal read-only Ionic.Zlib API-compatible shim for MSET-Decompiler.
// The original project depends on DotNetZip 1.10.1 (Ionic.Zlib.ZlibStream),
// which is not available locally. This shim implements decompression only:
// it strips the 2-byte zlib header and forwards to DeflateStream (raw deflate).
// The trailing adler32 checksum is ignored (read-only verification use).
using System;
using System.IO;
using System.IO.Compression;

namespace Ionic.Zlib
{
    public enum CompressionMode
    {
        Compress = 0,
        Decompress = 1
    }

    public class ZlibStream : Stream
    {
        private readonly DeflateStream inner;
        private readonly Stream baseStream;
        private bool disposedFlag;

        public ZlibStream(Stream stream, CompressionMode mode)
        {
            if (mode != CompressionMode.Decompress)
                throw new NotSupportedException("IonicZlibShim supports decompression only");
            if (stream == null)
                throw new ArgumentNullException("stream");
            this.baseStream = stream;
            int b0 = stream.ReadByte();
            int b1 = stream.ReadByte();
            if (b0 < 0 || b1 < 0)
                throw new InvalidDataException("Truncated zlib header");
            // CMF/FLG validation (CM=8 means deflate)
            if ((b0 & 0x0F) != 8)
                throw new InvalidDataException("Not a deflate zlib stream, CMF=0x" + b0.ToString("X2"));
            this.inner = new DeflateStream(stream, System.IO.Compression.CompressionMode.Decompress, true);
            this.disposedFlag = false;
        }

        public override bool CanRead { get { return true; } }
        public override bool CanSeek { get { return false; } }
        public override bool CanWrite { get { return false; } }
        public override long Length { get { throw new NotSupportedException(); } }
        public override long Position
        {
            get { throw new NotSupportedException(); }
            set { throw new NotSupportedException(); }
        }

        public override void Flush() { }

        public override int Read(byte[] buffer, int offset, int count)
        {
            return this.inner.Read(buffer, offset, count);
        }

        public override long Seek(long offset, SeekOrigin origin)
        {
            throw new NotSupportedException();
        }

        public override void SetLength(long value)
        {
            throw new NotSupportedException();
        }

        public override void Write(byte[] buffer, int offset, int count)
        {
            throw new NotSupportedException();
        }

        protected override void Dispose(bool disposing)
        {
            if (!this.disposedFlag)
            {
                if (disposing && this.inner != null)
                    this.inner.Dispose();
                this.disposedFlag = true;
            }
            base.Dispose(disposing);
        }
    }
}
