#include "StdAfx.h"

void MainFunction()
{

// ATENÇÃO! (1) LIGA / (0) DESLIGA  (Alguns precisam ser CONFIGURADOS, ative 1 à 1 testando cada ou a dll não vai deixar ativar o main.exe...)

	carrega.Splash_Screen				= 1; // Carrega imagem de splash na entrada (/GameGuard/Protect.bmd)
	carrega.Log_Txt_Hack                = 1; // Cria texto de log dos hacks detectados ( "GameGuard/Log.txt" )
	carrega.Message_Warning_En          = 0; // Mensagens de detecção de hack em inglês:   1 = Ingles / 0 = Português
	//Proteção de arquivos
	carrega.Carrega_serial_versao		= 0; // Carrega Configuraçoes Do Server Ip/Serial/Versao (precisa configurar os Offsets antes de usar)
	carrega.Verifica_Nome 	            = 0; // Verifica se o Nome.extenção do main / launcher existe na pasta
	carrega.Launcher_Ativo              = 0; // Ativa verificação do Launcher ativo na memória por nome (Configure o nome da janela no Launcher_ativo.cpp)
	carrega.Exe_Start				    = 0; // Executa "algum" executável pelo NOME, (obs: precisa estar na pasta do main e estarta o programa configurado quando estarta o main de novo )
	// CRC de arquivos
	carrega.Ativa_conferencia_CRC       = 0; // Ativa verificação de CRC à cada 70 segundos (Deve estar sempre ativo ou CRC não funfa)
	carrega.CRC_Just_One_time          	= 0; // Ativando esta opção a conferência de CRC acontece APENAS UMA VEZ depois de 60 segundos 
	carrega.CRC_Launcher			    = 0; // Carrega Verificaçao De CRC Do Launcher
	carrega.CRC_ProtectBMP		    	= 0; // Carrega Verificaçao De CRC da Protect.bmd 
	carrega.CRC_WebZenLogoOZJ			= 0; // Carrega Verificaçao De CRC da imagem de entrada do server 
	carrega.CRC_Player					= 0; // Carrega Verificaçao De CRC Do Player.bmd 
	carrega.CRC_7_Terrains				= 0; // Carrega Verificaçao Dos 7 Primeiros Terrain ("Data/World1/EncTerrain1.att") etc...
	//Carregar Glow (Mu Online)
	carrega.Glow						= 0; // Carrega Dll Glow, Obs: Versoes 97
	//Minimizer
	//carrega.Minimizer					= 0; // Carrega Minimizer
	//Detectores
	carrega.Detecta_Hide				= 0; // Detectar Hide Toolz  ( arrumeir mas não funfa, DETECTA JANELAS (hide) DO PRÓPRIO WIDNOWS, sempre dá dc! )
	carrega.Detecta_Dump				= 1; // Detectar DUMP
	carrega.Detecta_Window				= 1; // Detectar nome de janela
	carrega.Detecta_ClassName           = 1; // Detectar processos por classeName
	carrega.Detecta_Heuristica			= 0; // Detectar bad Words
	carrega.Detecta_Inject				= 0; // Detectar dll inject (Detecta inject por nome.extenção da dll injetada)
	carrega.Detecta_Kill                = 0; // Ativa contagem de threads ativos no main ( precisa configurar de acordo com a quantidade de threads do main ou não funciona )

    //Configurações que impedem de deletar / mudar a dll

	//carrega.Jump_asm					= "U‹ìjÿh°†h.h°";       // Descomentar no Serial_Versão.cpp para ativar (precisa configurar) Dá memoriset em algum JUMP no main.exe, no caso esse main.exe o ofsset era 0066D65D, sem a dll não inicia 
	carrega.Serial						= "UK4l32T426CaMOy9";	// Serial Do Servidor ( sem a dll não conecta ) = "UK4l32T426CaMOy9"  
	carrega.Versao						= "1;<4=";				// Versao Do Servidor ( sem a dll não conecta ) = "1;<4=";
    carrega.IP						    = "218.89.137.50";	    // Ip Do Servidor, é alfanumérico. (Launcher que usa memoriset no endereço inutiliza essa função ..
	//Configurações do server
	carrega.Nome_das_Janelas			= "Cheat App Detected";	           // Nome que aparece nas janelas de splash de detecção e minimizer
	carrega.Nome_do_Main				= "minia.exe";      // Nome.extenção do main para verificação e detecta kill 
	carrega.Nome_do_Launcher			= "Launcher.exe";  // Nome.extenção do main para verificação 
		
    //Configura CRCs de arquivos ( use algum gerador de CRC de sua preferência, usei o [Igorware hasher])
	carrega.CRC_PlayerBMD				= 0xd77eb164;			// Player.BMD
	carrega.CRC_Protect  				= 0xdcd33bfd;			// Protect.BMP
	carrega.CRC_WebLogo                 = 0xacdd7f2e;           // WebZenlogo.OZJ
	carrega.CRC_LauncherEXE	    		= 0x3c7e1293; 			// Launcher 
	carrega.CRC_Terrain1				= 0x5339965e;			// Terrain 1 
	carrega.CRC_Terrain2				= 0xc3e83648;			// Terrain 2 
	carrega.CRC_Terrain3				= 0x0847c665;			// Terrain 3 
	carrega.CRC_Terrain4				= 0x7cc0297c;			// Terrain 4 
	carrega.CRC_Terrain5				= 0x76487ad9;			// Terrain 5 
	carrega.CRC_Terrain6				= 0xb3b0cf70;			// Terrain 6 
	carrega.CRC_Terrain7				= 0x98fb5fca;           // Terrain 7 
}

