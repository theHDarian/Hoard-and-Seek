using System;
using Hoard;

class Checks
{
    static int count;
    static void Expect(bool ok,string name)
    {
        if(!ok)throw new Exception(name);
        Console.WriteLine("OK  "+name); count++;
    }
    static byte[] Solid(byte red,byte green,byte blue)
    {
        var data=new byte[Pigment.Bytes];
        for(int i=0;i<data.Length;i+=3) {data[i]=red;data[i+1]=green;data[i+2]=blue;}
        return data;
    }
    static void Main(string[] args)
    {
        // Separate process for the PC comparison tool. Only the numeric result leaves it.
        if(args.Length==2 && args[0]=="--coverage")
        {
            var tone=Enum.Parse<Tone>(args[1],true);
            var frame=new byte[Pigment.Bytes];
            Console.OpenStandardInput().ReadExactly(frame);
            var percent=Pigment.Coverage(frame,tone);
            Console.WriteLine(Pigment.Quality(frame)==null ? percent : -1);
            Array.Clear(frame);
            return;
        }
        var s=Grade.Strong; var p=Grade.Partial; var n=Grade.Absent;
        Expect(new Score(12,s,s).Gold==92,"T03 red apple");
        Expect(new Score(6,s,p).Gold==76,"T03 red mug");
        Expect(new Score(9,n,s).Gold==54,"T03 green ball");
        Expect(new Score(3,n,n).Gold==0,"T03 no match, no bonus");
        try {new Score(0,(Grade)5);throw new Exception("bad grade accepted");}
        catch(ArgumentException){Expect(true,"T04 bad grade rejected");}
        Expect(Pigment.Rate(11)==n && Pigment.Rate(12)==p && Pigment.Rate(41)==p && Pigment.Rate(42)==s,"grade cutoffs");
        Expect(Pigment.Classify(245,30,24)==Tone.Red && Pigment.Classify(114,14,11)==Tone.Red,"red, two exposures");
        Expect(Pigment.Classify(25,65,224)==Tone.Blue,"blue");
        Expect(Pigment.Classify(22,156,55)==Tone.Green,"green");
        Expect(Pigment.Classify(238,212,12)==Tone.Yellow,"yellow");
        Expect(Pigment.Classify(161,161,161)==Tone.Other,"neutral");
        Expect(Pigment.Classify(201,141,91)==Tone.Other,"tan");
        var red=Solid(197,32,47);var blue=Solid(22,67,187);
        var game=new Round();
        game.Start(10);
        Expect(!game.Capture(null,10,10),"T02 missing crop");
        Expect(!game.Capture(red,9.99,10.1),"previous round rejected");
        Expect(!game.Capture(red,11,12),"stale frame rejected");
        Expect(!game.Capture(Solid(8,10,10),12,12.1),"T02 covered lens");
        Expect(!game.Capture(Solid(255,255,255),12.2,12.3),"T02 blown exposure");
        Expect(game.Capture(blue,13,13.1),"review first frame");
        game.Retake(16);
        Expect(game.Still==null && game.Phase==Stage.Hunt && game.Remaining(16)==24,"retake resumes original deadline");
        Expect(game.Capture(red,21.8,22),"fresh frame");
        Array.Clear(red,0,red.Length);
        Expect(game.Still[0]==197,"review is immutable relative to feed");
        game.Confirm(27);
        Expect(game.Still==null && game.Points.Gold==92 && game.Bank==0,"T05 capture time locks speed");
        game.Confirm(27.1);game.Tick(30);game.Tick(31);game.Confirm(32);
        Expect(game.Bank==92,"T06 local award exactly once");
        game.Start(40);
        Expect(game.Capture(blue,70,70),"T05 exact deadline");
        game.Confirm(71);game.Tick(78);
        Expect(game.Bank==172 && game.Points.Speed==0,"deadline has no speed bonus");
        game.Start(80);
        Expect(!game.Capture(blue,110,110.001) && game.Phase==Stage.Award,"T05 late entry");
        game.Start(120);game.Capture(blue,121,121);game.Tick(137);
        Expect(game.Still==null && game.Phase==Stage.Hunt,"automatic discard after 15s");
        game.Pass("Skipped",138);
        Expect(game.Phase==Stage.Award && game.Bank==172,"pass keeps bank");
        game.Start(140);game.Tick(171);
        Expect(game.Phase==Stage.Award && game.Bank==172,"timeout and replay");
        SeatChecks.Run(Expect);
        ColourChecks.Run(Expect,red:Solid(197,32,47));
        Console.WriteLine("Passed "+count+" checks.");
    }
}
