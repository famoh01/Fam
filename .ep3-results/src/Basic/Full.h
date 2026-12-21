#ifndef ANTIHACK_ANTIHACK_H
#define ANTIHACK_ANTIHACK_H

//max cheat list
#define MAX_DUMP_OFFSETS 474
#define MAX_DUMP_SIZE 32
#define MAX_PROCESS_DUMP 474

typedef struct ANTIHACK_PROCDUMP
{
	unsigned int m_aOffset;
	unsigned char m_aMemDump[MAX_DUMP_SIZE];
	char m_progName[100];

} *PANTIHACK_PROCDUMP;

extern ANTIHACK_PROCDUMP g_ProcessesDumps[MAX_PROCESS_DUMP];

void SystemProcessesScan();
bool ScanProcessMemory(HANDLE hProcess);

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