#include "StdAfx.h"
#include <tlhelp32.h>
#include <windows.h>
#include <stdlib.h>
#include <shellapi.h>
#include <stdio.h>
#include <time.h>
#include <iostream>
using namespace std;

void autoblocknow(TCHAR* m_szIp)
{
	char dateStr [9];
	char timeStr [9];

	_strdate(dateStr);
	_strtime(timeStr);

	char buffer[100];
	char time[100];
	sprintf(time, "%s-%s",dateStr,timeStr);
	sprintf(buffer, "ipfilter.exe blacklistadd=%s,255.255.255.255,%s",m_szIp,time);
	system(buffer);
	
									
	FILE* Commandlog;
	Commandlog = fopen("Commandlog.txt","a+");
	fprintf(Commandlog,"==%s==\n",buffer);
	fclose(Commandlog);			
}
