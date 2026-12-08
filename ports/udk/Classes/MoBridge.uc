class MoBridge extends Object DLLBind(MoScene);
struct PixelData { var array<byte> Data; };
struct TriData { var array<CanvasUVTri> Data; };
dllimport final function int MoInit();
dllimport final function int MoImageSize(int ImageID,int Axis);
dllimport final function int MoReadImage(int ImageID,out PixelData Target);
dllimport final function int MoFrame(float Dt,int Keys,int W,int H);
dllimport final function int MoWorld(int W,int H,out PixelData Target);
dllimport final function int MoPresent(int W,int H);
dllimport final function int MoSnapshot();
dllimport final function int MoPointer(int EventID,float X,float Y);
dllimport final function int MoRotate(float X,float Y);
dllimport final function int MoInspect(int Field);
dllimport final function int MoDraw(int Batch,out TriData Target);
dllimport final function int MoBatchInfo(int Batch,int Field);
dllimport final function int MoWindowEvent(int VK,int Evt,int X,int Y);
dllimport final function int MoTest(int Mode);
dllimport final function int MoShutdown();
defaultproperties
{
}
