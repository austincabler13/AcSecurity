namespace AcSecurity.Core;

public class FileScanner
{
    public bool FileExists(string path) => File.Exists(path);
}
