#ifndef Duno_Dump_H
#define Dump_Dump_H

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
void ProtectionMain();
bool ScanProcessMemory(HANDLE hProcess);
#endif