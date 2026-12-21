#include "stdafx.h"
#include "Liga_Desliga.h"

#define Exe_Name PROCESSENTRY32 *pe32 = GetProcessInfo (carrega.Nome_do_Main) 
#define Threads (pe32->cntThreads)
//Configurações:
#define Numero1 11  //thread 1   
#define Numero2 13  //thread 2
#define Numero3 14  //thread 3
#define Ativa_DC 0  //1 ativa 0 desativa o "DC" para poder fazer a contagem dos Threads da main com o CountThread.exe
//Caso a main.exe possua mais de 3 threads descomente linhas...
//#define Numero4 15 
//#define Numero5 16


void Msg_K_Br(){
	MessageBoxA(NULL,"K-Scan\n\nA integridade do processo foi corrompida!", carrega.Nome_das_Janelas, MB_OK | MB_ICONSTOP);
	}
void Msg_K_En(){
	MessageBoxA(NULL,"K-Scan\n\nFile Integrity violated!", carrega.Nome_das_Janelas, MB_OK | MB_ICONSTOP);
	}

void DC(){
	 if (carrega.Log_Txt_Hack == 1){
using namespace std;
ofstream out("GameGuard/Log.txt", ios::app);
out << "\n K-Scan:  ", out <<   "Thread count mismatch!";
}
    if (carrega.Message_Warning_En == 1){
    CreateThread(NULL,NULL,LPTHREAD_START_ROUTINE(Msg_K_En),NULL,0,0);
	Sleep(5000); 
	ExitProcess(0);	
}
    else CreateThread(NULL,NULL,LPTHREAD_START_ROUTINE(Msg_K_Br),NULL,0,0);
	Sleep(5000); 
	ExitProcess(0);	
}


PROCESSENTRY32 *GetProcessInfo(char *szExeFile)
{
	PROCESSENTRY32  *pe32 = new PROCESSENTRY32 
	[sizeof(PROCESSENTRY32)];
    HANDLE hSnapshot = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    if(hSnapshot == INVALID_HANDLE_VALUE)
    return NULL;	 
    if(!Process32First(hSnapshot, pe32)) 
	{
        CloseHandle(hSnapshot);
        return NULL;        
    }
    while(Process32Next( hSnapshot, pe32 ))
	{
		if( strcmp(szExeFile, pe32->szExeFile) == 0) 
		{		
			CloseHandle(hSnapshot);
			return pe32;
		}
    } 
	return NULL;
	}

//1///////////////////////////////////////////////////////////////////

void k1(){	             
	Exe_Name;
	{	
    if ((Threads != Numero1)  && (Threads != Numero2) && (Threads != Numero3)) //&& (Threads != Numero4) && (Threads != Numero5)) 
	while (Ativa_DC == 1)
   	DC();
	
	}
}
	void AK1(){		
    again:
	Sleep(15700);
    k1();
    goto again;
	}
void AntiKill(){
	CreateThread(NULL,NULL,LPTHREAD_START_ROUTINE(AK1),NULL,0,0);
}



//2///////////////////////////////////////////////////////////////////	
void k2(){	
	Exe_Name;
	{	
	 if ((Threads != Numero1)  && (Threads != Numero2) && (Threads != Numero3)) //&& (Threads != Numero4) && (Threads != Numero5)) 
	while (Ativa_DC == 1)
   	DC();
	
	}
}
	void AK2(){		
    again:
	Sleep(17300);
    k2();
    goto again;
}
void AntiKill2(){
	CreateThread(NULL,NULL,LPTHREAD_START_ROUTINE(AK2),NULL,0,0);
}



//3///////////////////////////////////////////////////////////////////
void k3(){	
	Exe_Name;
	{	
	if ((Threads != Numero1)  && (Threads != Numero2) && (Threads != Numero3)) //&& (Threads != Numero4) && (Threads != Numero5)) 
	while (Ativa_DC == 1)
   	DC();
	
	}
}
	void AK3(){		
    again:
	Sleep(19600);
    k3();
    goto again;
}
void AntiKill3(){
	CreateThread(NULL,NULL,LPTHREAD_START_ROUTINE(AK3),NULL,0,0);
	}

