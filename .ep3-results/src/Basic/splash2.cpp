#include "stdafx.h"
#include "Liga_Desliga.h"
#include "Splash.h"

void SplashShow() 
{
    CSplash splash1(TEXT(".\\GameGuard/Protect.bmp"), RGB(128, 128, 128));
    splash1.ShowSplash();
    Sleep(5000);

    //  Close the splash screen
    splash1.CloseSplash();
}



