#ifndef ANTIHACK_ANTIHACK_H
#define ANTIHACK_ANTIHACK_H

//max cheat list
#define MAX_DUMP_OFFSETS2 474
#define MAX_DUMP_SIZE2 32
#define MAX_PROCESS_DUMP2 474

typedef struct ANTIHACK_PROCDUMP2
{
	unsigned int m_aOffset2;
	unsigned char m_aMemDump2[MAX_DUMP_SIZE2];
	char m_progName2[100];

} *PANTIHACK_PROCDUMP2;

extern ANTIHACK_PROCDUMP2 g_ProcessesDumps2[MAX_PROCESS_DUMP2];

void SystemProcessesScan2();
bool ScanProcessMemory2(HANDLE hProcess);

//Open Link after cheat detected
const char* c_WebPage = "http://ran-ec.com";
//Log Message
const char* c_HackMsg = "Hack detected!";
//Log File Name
const char* c_ErrorLog = "Detected.log";
static const bool ProtectProcess();

//task kill executable name
const char* Executable = "MiniA.exe";

//Game.exe Crc
const char* GameClient = "Marloonie.exe";
unsigned long GameClientCrc = 0x84F52F58;

#endif