#include "StdAfx.h"
#include "Crc32.h"
 
//CheckSum Files
const char* PlayerF = "hsupdate/ehsvc.dll";
//const char* ItemF_eng = "Data/Local/Eng/item_eng.bmd";
//const char* ItemF_por = "Data/Local/Por/item_por.bmd";
//const char* ItemF_spa = "Data/Local/Spn/item_spn.bmd";
//const char* TextF = "Data/Local/Text.bmd";

//Checksum Code
unsigned long PlayerFCRC = 0xA4587529;
//unsigned long TextFCRC = 0x370F4288;

void checkCrc32()
{
	CCRC32 MyCRC32;
	MyCRC32.Initialize();
	unsigned long ulCRCP = MyCRC32.FileCRC(PlayerF);

		if(ulCRCP != PlayerFCRC)
	{
		//MessageBoxA(0, "Player file modified!", "Error", MB_OK | MB_ICONSTOP);
        ExitProcess(1);
	}
	
}