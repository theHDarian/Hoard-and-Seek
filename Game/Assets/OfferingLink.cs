using System;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Threading.Tasks;
using UnityEngine;

namespace Hoard
{
    // Unity's synchronization context keeps callbacks on the scene thread.
    public sealed class OfferingLink : IDisposable
    {
        public readonly bool Demo, Fixture;
        public bool Connected {get; private set;}
        public string Error {get; private set;}
        readonly string tag;
        readonly Round round;
        readonly Action<int> act;
        readonly Action<byte[],double> deliver;
        TcpListener listener;
        TcpClient peer;
        public OfferingLink(Round game,Action<int> action,Action<byte[],double> frame)
        {
            round=game; act=action; deliver=frame;
#if UNITY_ANDROID && !UNITY_EDITOR
            using(var unity=new AndroidJavaClass("com.unity3d.player.UnityPlayer"))
            using(var activity=unity.GetStatic<AndroidJavaObject>("currentActivity"))
            using(var intent=activity.Call<AndroidJavaObject>("getIntent"))
            {
                tag=intent.Call<string>("getStringExtra","hoardLink");
                Fixture=intent.Call<int>("getIntExtra","fixture",0)==1;
            }
#endif
            Demo=string.IsNullOrEmpty(tag);
            Connected=Demo;
            if(!Demo) Listen();
        }

        static async Task Read(NetworkStream stream,byte[] data)
        {
            int got=0;
            while(got<data.Length)
            {
                int n=await stream.ReadAsync(data,got,data.Length-got);
                if(n==0) throw new EndOfStreamException();
                got+=n;
            }
        }
        async void Listen()
        {
            byte[] crop=new byte[Pigment.Bytes];
            try
            {
                listener=new TcpListener(IPAddress.Loopback,38492);
                listener.Start(1);
                peer=await listener.AcceptTcpClientAsync();
                peer.NoDelay=true;
                using var stream=peer.GetStream();
                var hello=System.Text.Encoding.ASCII.GetBytes("HUNT1 "+tag+"\n");
                await stream.WriteAsync(hello,0,hello.Length);
                byte[] header=new byte[5], status=new byte[7];
                while(listener!=null)
                {
                    // The host can send only a fixed-size RGB square plus a small control packet.
                    await Read(stream,header);
                    if(header[2]>1) throw new InvalidDataException();
                    if(header[2]==1)
                    {
                        double began=Time.realtimeSinceStartupAsDouble;
                        await Read(stream,crop);
                        if(round.Phase==Stage.Hunt)
                            deliver(crop,began-(header[3]+256*header[4])/1000d);
                        Array.Clear(crop,0,crop.Length);
                    }
                    Connected=true;
                    if(header[0]>0 && header[1]==(int)round.Phase) act(header[0]);
                    status[0]=(byte)round.Phase;
                    status[1]=(byte)round.Number;
                    status[2]=(byte)round.Bank;
                    status[3]=(byte)(round.Bank>>8);
                    status[4]=(byte)round.Points.Gold;
                    status[5]=(byte)round.Percent;
                    status[6]=(byte)(round.Notice==null ? 0 : 1);
                    await stream.WriteAsync(status,0,status.Length);
                }
            }
            catch(Exception e)
            {
                if(listener!=null) Error=e.GetType().Name;
            }
            finally
            {
                Array.Clear(crop,0,crop.Length);
                Dispose();
            }
        }
        public void Dispose()
        {
            Connected=false;
            var l=listener;
            listener=null;
            peer?.Close(); l?.Stop();
        }
    }
}
