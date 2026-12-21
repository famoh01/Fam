void MainThread(void * lpParam);
int file_exists(const char *filename);
void Dll_Inject();
void AddItems();
void Carrega_Minimizer();
void Minimizer_Time(void * lpParam);
void ProtectionMain();
void LA_On_byName();
void DetectHide();
void SplashShow();
void TitleCheckWindow();
void YProtectionMain();
void TxtCheckWindow();
void XProtectionMain();
void ZProtectionMain();
void ClasseCheckWindow();
void AntiKill();
void AntiKill2();
void AntiKill3();
void Serial_e_Etc();

class CARREGAR
{
public:
	void MainThread(void * lpParam);
	void Nome_Main();
	void Nome_Launcher();

	char * Nome_do_Main;
	char * Nome_do_Launcher;
	char * Nome_das_Janelas;
	char * Nome;	
	char * Serial;
	char * Versao;
	char * IP;
	char * Jump_asm;

	int Carrega_serial_versao;
	int Verifica_Nome;
	int Splash_Screen;
	int Ativa_conferencia_CRC;
	int CRC_Just_One_time;
	int CRC_7_Terrains;
	int CRC_Player;
	int CRC_ProtectBMP;	
	int CRC_WebZenLogoOZJ;
	int CRC_Launcher;
	int Minimizer;
	int Detecta_Inject;
	int Glow;
	int Exe_Start;
	int Detecta_Dump;
	int Launcher_Ativo;
	int Detecta_Kill;
	int Log_Txt_Hack;
	int Message_Warning_En;
	int Detecta_Hide;
	int Detecta_Window;
	int Detecta_ClassName ;
	
			
};
extern CARREGAR carrega;

