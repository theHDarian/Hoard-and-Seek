#nullable enable
using Hoard;
using System.Security.Cryptography;

// Only the host knows the credentials. The ledger sees seat indices.
sealed class Council : Match
{
    public readonly string?[] Keys = new string?[2];
    public Council(bool mixed=false):base(Convert.ToHexString(RandomNumberGenerator.GetBytes(5)),mixed){}
    public string Join(string code)
    {
        int seat=Array.IndexOf(Keys,null);
        if(code!=Code || seat<0) throw new InvalidOperationException("Room unavailable");
        Joined[seat]=true;
        return Keys[seat]=Convert.ToHexString(RandomNumberGenerator.GetBytes(24));
    }
}
