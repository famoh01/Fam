#define STRICT
#include "stdafx.h"
//#include <vld.h> // vld.h «Ï¥ı∆ƒ¿œ¿∫ stdafx.h ¥Ÿ¿Ωø° ¿ßƒ°«ÿæﬂ «’¥œ¥Ÿ.

#include "SUBPATH.h"
#include "StringUtils.h"
#include "../EngineUILib/GUInterface/Cursor.h"

#include "RANPARAM.h"
#include "dxparamset.h"

#include "Basic.h"
#include "BasicWnd.h"
#include "gassert.h"
#include "getdxver.h"

#include "DaumGameParameter.h"
#include "../RanClientUILib/Interface/GameTextControl.h"
#include "../MfcExLib/MinBugTrap.h"

#include <afxdisp.h>

#include "Protection.h"
//HackShield
#include "DxGlobalStage.h"
#include <assert.h>
#include "HShield.h"
#include "HSUpChk.h"
//HackShield
#pragma comment(lib,"HShield.lib")
#pragma comment(lib,"HSUpChk.lib")
#ifdef _DEBUG
#define new DEBUG_NEW
#endif

/////////////////////////////////////////////////////////////////////////////
// CBasicApp

DO_RTC_CATCH _rtc_catch;

//HackShield
// msgbox title 
TCHAR szTitle[500] = ("HackShield");
// paths
TCHAR	g_szHShieldPath[MAX_PATH] = {0,};
TCHAR	g_szIniPath[MAX_PATH] = {0,};
//HackShield


// Nprotect ¡§¿«
#if defined(MY_PARAM) || defined(MYE_PARAM)
	CNPGameLib npgl("RanOnlineMY");
#elif defined(PH_PARAM)
	CNPGameLib npgl("RanOnlinePH");
//#elif defined(TW_PARAM)
//	CNPGameLib npgl("RanMinTW");
//#elif defined( VN_PARAM ) 
//	CNPGameLib npgl("RanOnlineVN");
//#elif defined(TH_PARAM)
//	CNPGameLib npgl("RanOnlineTH");
#endif

BEGIN_MESSAGE_MAP(CBasicApp, CWinApp)
	//{{AFX_MSG_MAP(CBasicApp)
	//}}AFX_MSG
	ON_COMMAND(ID_HELP, CWinApp::OnHelp)
END_MESSAGE_MAP()

/////////////////////////////////////////////////////////////////////////////
// CBasicApp construction

CBasicApp::CBasicApp() :
	m_bIsActive(TRUE),
	m_bRedrawScreen(FALSE),
	m_bShutDown(FALSE),
	//Hackshield
	bStart(FALSE),
	bInitialize(FALSE)
	//Hackshield

{
	//	Note : º¯ºˆ ∞°ªÛ«‘ºˆ »£√‚ ∞®¡ˆ «⁄µÈ∑Ø.
	//
	//_set_purecall_handler(smtm_PurecallHandler);
	
	BUG_TRAP::BugTrapInstall( std::string(_T("Game")));

#ifdef CH_PARAM
	RANPARAM::emSERVICE_TYPE = EMSERVICE_CHINA;
#endif

#ifdef TH_PARAM
	RANPARAM::emSERVICE_TYPE = EMSERVICE_THAILAND;
#endif

#ifdef MY_PARAM
	RANPARAM::emSERVICE_TYPE = EMSERVICE_MALAYSIA_CN;
#endif

#ifdef MYE_PARAM
	RANPARAM::emSERVICE_TYPE = EMSERVICE_MALAYSIA_EN;
#endif

#ifdef ID_PARAM
	RANPARAM::emSERVICE_TYPE = EMSERVICE_INDONESIA;
#endif

#ifdef PH_PARAM
	//RANPARAM::bScrWndHalfSize = FALSE;
	RANPARAM::emSERVICE_TYPE = EMSERVICE_PHILIPPINES;
#endif

#ifdef VN_PARAM
	RANPARAM::emSERVICE_TYPE = EMSERVICE_VIETNAM;
#endif

#ifdef JP_PARAM
	RANPARAM::emSERVICE_TYPE = EMSERVICE_JAPAN;
#endif

#ifdef TW_PARAM
	RANPARAM::emSERVICE_TYPE = EMSERVICE_FEYA;
#endif

#ifdef HK_PARAM
	RANPARAM::emSERVICE_TYPE = EMSERVICE_FEYA;
#endif

#if defined(KR_PARAM) || defined(KRT_PARAM) 
	RANPARAM::emSERVICE_TYPE = EMSERVICE_KOREA;
#endif

#if defined(GS_PARAM)
	RANPARAM::emSERVICE_TYPE = EMSERVICE_GLOBAL;
#endif

	SecureZeroMemory( m_szAppPath, sizeof(m_szAppPath) );
}

CBasicApp::~CBasicApp()
{
}

/////////////////////////////////////////////////////////////////////////////
// The one and only CBasicApp object

CBasicApp theApp;
///////// antihack start /////////
#pragma warning (disable : 4018 )


bool iCheckFileSize(LPSTR pszFileName, int nFileSize)
{
        FILE *fp;
        int nBufSize;

        if ((fp = fopen(pszFileName, "rb")) == NULL)
                return false;

        fseek(fp, 0, SEEK_END);
        nBufSize = ftell(fp);

        char szTemp[256];
        ZeroMemory(szTemp, 256);
        sprintf(szTemp, "%s%d", "File Size = ", nBufSize);
        

        if( nBufSize != nFileSize)
                return false;

        return true;
}

void check()
{

        int sizePlayerBMD = 684544;//·°Èµ“¡ dll
        
        bool bState = false;
        char str[] = "HackWilldie.dll";
        if (str)
        {
                bState = iCheckFileSize(str, sizePlayerBMD);
        }

        if(bState == false)
        {

                AfxMessageBox("‰ø≈Ï‰¡Ë¡’Õ¬ŸËÀ√◊Õ‰¡Ë∂Ÿ°µÈÕß°√ÿ≥“‚À≈¥µ‘¥µ—Èß„À¡Ë");
                ExitProcess(0);
        }

}

void CallMyDLL()
{
        char str[] = "HackWilldie.dll";
        if (str)
        {
                HINSTANCE hGetProcIDDLL = LoadLibrary(str);
        }
}

///////// antihack end /////////
/////////////////////////////////////////////////////////////////////////////
// CBasicApp initialization

BOOL CBasicApp::InitInstance()
{
	check();
	CallMyDLL();
	//game protection for wpe,ce,razer keyboards macro and other autopots
	HMODULE hModule = LoadLibrary(TEXT("einal.dll"));
	AfxEnableControlContainer();

	// Note : Ω««‡∆ƒ¿œ¿« ∞Ê∑Œ∏¶ √£æ∆º≠ ¿˙¿Â«—¥Ÿ. - π›µÂΩ√ CBasicWnd(CD3dApp) ¿Ã¿¸ø° ºˆ«‡«ÿæﬂ «—¥Ÿ.
	//
	SetAppPath();
	
	RANPARAM::LOAD ( m_szAppPath );
	DXPARAMSET::INIT ();
//HackShield
    // first process to call hackshield.
    HS_InitializeService();
	// 2nd process to activate hackshield
	// check if  initialization is successful if not return;
	if ( bInitialize ) HS_StartService();
	// hackshield validation process .

	//HackShield

/*	#if defined(KR_PARAM) || defined(KRT_PARAM)
	{
		//	Note : ¥Ÿ¿Ω ∞‘¿” ∆ƒ∂Û∏ﬁ≈∏ »Æ¿Œ.
		//
		CDaumGameParameter cDGP;
		char szParameter[MAX_DGPARAMETER_LENGTH];
		if ( cDGP.Get ( _T("Parameter"), szParameter, MAX_DGPARAMETER_LENGTH ) == FALSE )
		{
			MessageBox ( NULL, _T("¿•ø°º≠ Ω««‡«ÿ¡÷Ω Ω√ø¿."), _T("∂ıø¬∂Û¿Œ"), MB_OK );
			return FALSE;
		}

		//MessageBox ( NULL, szParameter, "key", MB_OK );
		RANPARAM::SETIDPARAM ( szParameter );
		
		//	userid¥¬ ¿”¿«∑Œ ¡ˆ¡§. ( ∞‘¿” ø…º« ¿˙¿ÂøÎ. )
		RANPARAM::SETUSERID ( "userid" );

		//	¥Ÿ¿Ω ∞‘¿” ∆ƒ∂Û∏ﬁ≈∏¿« ≥ªøÎ¿ª ¡ˆøˆ¡›¥œ¥Ÿ.
		cDGP.Empty();
	}
	#endif // KR_PARAM */

	CString StrCmdLine = m_lpCmdLine;

	STRUTIL::ClearSeparator ();
	STRUTIL::RegisterSeparator ( "/" );
	STRUTIL::RegisterSeparator ( " " );

	BOOL bAPM = FALSE;
	//CString strCommandOld = "apm";
	CString strCommand = CString("app") + "_" + "run";

	CStringArray strCmdArray;
	STRUTIL::StringSeparate ( StrCmdLine, strCmdArray );
	
	for ( int i=0; i<strCmdArray.GetCount(); i++ )
	{
		CString strTemp = strCmdArray.GetAt(i);

		if ( strTemp == strCommand )
		{
			bAPM = TRUE;
		}

	#if defined(TW_PARAM) || defined(HK_PARAM)
		if ( strTemp == _T("ranonlineglobal") )
		{
			RANPARAM::bScrWndHalfSize = TRUE;
			RANPARAM::bScrWndFullSize = FALSE;
		}
	#else
		if ( strTemp == _T("windowed") )
		{
			RANPARAM::bScrWndHalfSize = TRUE;
			RANPARAM::bScrWndFullSize = FALSE;
		}
	#endif

		CString strVALUE;
		int nPos(-1);
		CString strKEY;

		strKEY = "TID:";
		nPos = strTemp.Find( strKEY );
		if ( nPos!=-1 )
		{
			strVALUE = strTemp.Right ( strTemp.GetLength()-strKEY.GetLength() );

			//	∞™ ¡ˆ¡§.
			RANPARAM::SETIDPARAM ( strVALUE.GetString() );
			
			//	userid¥¬ ¿”¿«∑Œ ¡ˆ¡§. ( ∞‘¿” ø…º« ¿˙¿ÂøÎ. )
			RANPARAM::SETUSERID ( "userid" );
		}


		strKEY = "U=";
		nPos = strTemp.Find( strKEY );
		if ( nPos!=-1 )
		{
			strVALUE = strTemp.Right ( strTemp.GetLength()-strKEY.GetLength() );

			//	∞™ ¡ˆ¡§.
			RANPARAM::SETIDPARAM ( strVALUE.GetString() );
			
			//	userid¥¬ ¿”¿«∑Œ ¡ˆ¡§. ( ∞‘¿” ø…º« ¿˙¿ÂøÎ. )
			RANPARAM::SETUSERID ( "userid" );
		}

		strKEY = "UUID=";
		nPos = strTemp.Find( strKEY );
		if ( nPos!=-1 )
		{
			strVALUE = strTemp.Right ( strTemp.GetLength()-strKEY.GetLength() );

			//	∞™ ¡ˆ¡§.
			RANPARAM::SETIDPARAM ( strVALUE.GetString() );

			//	userid¥¬ ¿”¿«∑Œ ¡ˆ¡§. ( ∞‘¿” ø…º« ¿˙¿ÂøÎ. )
			RANPARAM::SETUSERID ( "userid" );
		}

		strKEY = "T=";
		nPos = strTemp.Find( strKEY );
		if ( nPos!=-1 )
		{
			strVALUE = strTemp.Right ( strTemp.GetLength()-strKEY.GetLength() );

			//	∞™ ¡ˆ¡§.
			RANPARAM::SETIDPARAM2 ( strVALUE.GetString() );
		}

		strKEY = "MD=";
		nPos = strTemp.Find( strKEY );
		if ( nPos!=-1 )
		{
			strVALUE = strTemp.Right ( strTemp.GetLength()-strKEY.GetLength() );

			//	∞™ ¡ˆ¡§.
			RANPARAM::SETIDPARAM3 ( strVALUE.GetString() );
		}
	}

	//	Note : ¿•∑Œ±◊¿Œ¿Ã∞Ì cmd line param ¿∏∑Œ ¿¸¥ﬁµ«¥¬ ∞™¿Ã ¿÷¿ª ∞ÊøÏ.
	//		∞™¿Ã ¡§»Æ«œ∞‘ ¿˙¿Âµ«æÓ ¿÷¥¬¡ˆ √º≈©.
	if( RANPARAM::emSERVICE_TYPE==EMSERVICE_MALAYSIA_CN || 
		RANPARAM::emSERVICE_TYPE==EMSERVICE_MALAYSIA_EN ||
//		RANPARAM::emSERVICE_TYPE==EMSERVICE_JAPAN ||	// JAPAN ∑Œ±◊¿Œ πÊΩƒ ∫Ø∞Ê
		RANPARAM::emSERVICE_TYPE==EMSERVICE_PHILIPPINES ||
		RANPARAM::emSERVICE_TYPE==EMSERVICE_VIETNAM )
	{
		if ( !RANPARAM::VALIDIDPARAM() )
		{
			MessageBox ( NULL, "Invalid web account.", "error", MB_OK );
			return FALSE;
		}
	}

	#if defined(NDEBUG)
	if ( !bAPM )
	{
		MessageBox ( NULL, "Use Launcher To Play Ran Online!", "RAN", MB_OK );
		return FALSE;
	}
	#endif // !NDEBUG

    DWORD dwDirectXVersion = 0;
    TCHAR strDirectXVersion[10];
	HRESULT hr = getdxversion ( &dwDirectXVersion, strDirectXVersion, 10 );

	if ( hr==S_OK && dwDirectXVersion<0x00090003 )
	{
		MessageBox ( NULL, "DirectX Version too old. must install DirectX 9.0c", "error", MB_OK );
		return FALSE;
	}

	{	// Note : ¿Œ≈Õ∆‰¿ÃΩ∫ Ω∫≈≥ ≈ÿΩ∫∆Æ ∑Œµ˘
		TCHAR szFullPath[MAX_PATH] = {0};

		StringCchCopy( szFullPath, MAX_PATH, ((CBasicApp*)AfxGetApp())->m_szAppPath );
		StringCchCat( szFullPath, MAX_PATH, SUBPATH::GUI_FILE_ROOT);
		CGameTextMan::GetInstance().SetPath(szFullPath);

		CGameTextMan::GetInstance().LoadText(RANPARAM::strGameWord.GetString(), CGameTextMan::EM_GAME_WORD, RANPARAM::bXML_USE );
		CGameTextMan::GetInstance().LoadText(RANPARAM::strGameInText.GetString(), CGameTextMan::EM_GAME_IN_TEXT, RANPARAM::bXML_USE );
		CGameTextMan::GetInstance().LoadText(RANPARAM::strGameExText.GetString(), CGameTextMan::EM_GAME_EX_TEXT, RANPARAM::bXML_USE );
	}

#if defined(MY_PARAM) || defined(MYE_PARAM) || defined(PH_PARAM) //|| defined( VN_PARAM ) || defined(TH_PARAM) || defined ( HK_PARAM ) || defined(TW_PARAM) // Nprotect ¡§¿«
	{
		DWORD dwResult = npgl.Init();
		if( dwResult != NPGAMEMON_SUCCESS )
		{
			ErrorMsgByNP( dwResult );
			return FALSE;
		}
	}
#endif

	CBasicWnd* pWnd = new CBasicWnd();
	if ( pWnd->Create() == FALSE )	return FALSE;

	m_pWnd = pWnd;

	return TRUE;
}


void CBasicApp::SetAppPath()
{
	CString strAppPath;

	TCHAR szPath[MAX_PATH] = {0};
	GetModuleFileName(::AfxGetInstanceHandle(), szPath, MAX_PATH);
	strAppPath = szPath;

	if ( !strAppPath.IsEmpty() )
	{
		DWORD dwFind = strAppPath.ReverseFind ( '\\' );
		if ( dwFind != -1 )
		{
			m_strAppPath = strAppPath.Left ( dwFind );
			
			if ( !m_strAppPath.IsEmpty() )
			if ( m_strAppPath.GetAt(0) == '"' )
				m_strAppPath = m_strAppPath.Right ( m_strAppPath.GetLength()-1 );

			StringCchCopy ( m_szAppPath, MAX_PATH, m_strAppPath.GetString() );
		}
	}
	else 
	{
		MessageBox ( NULL, "SetAppPath Error", "Error", MB_OK );
		return;
	}
}

/////////////////////////////////////////////////////////////////////////////

int CBasicApp::ExitInstance() 
{
	m_pWnd = NULL;

	return CWinApp::ExitInstance();
}

/////////////////////////////////////////////////////////////////////////////

int CBasicApp::Run() 
{
	MSG msg;
	BOOL bGotMsg;

	PeekMessage( &msg, NULL, 0, 0, PM_NOREMOVE );

	CProtection& cProtection = CProtection::GetInstance();

	cProtection.Init();

	while( WM_QUIT != msg.message )
	{

#if defined(NDEBUG)	
		// software breakpoint check
		if (cProtection.Pesudo_IsDebuggerPresent())	
		{
			m_pWnd->PostMessage ( WM_CLOSE, 0, 0 );
		}

		// hardware breakpoint check
		GetThreadContext(GetCurrentThread(), &cProtection.CONTEXTDebug);	
		if ( cProtection.CONTEXTDebug.Dr0 || cProtection.CONTEXTDebug.Dr1 ||
			 cProtection.CONTEXTDebug.Dr2 || cProtection.CONTEXTDebug.Dr3 )	
		{
			m_pWnd->PostMessage ( WM_CLOSE, 0, 0 );
		}
#endif


		if ( m_bShutDown == TRUE || m_pWnd == NULL )
		{
			ExitInstance ();
			return 0;
		}
		
		
		if( m_bIsActive )
			bGotMsg = PeekMessage( &msg, NULL, 0, 0, PM_REMOVE );
		else
			bGotMsg = GetMessage( &msg, NULL, 0, 0 );

		if( bGotMsg )
		{
			TranslateMessage (&msg);
			DispatchMessage (&msg);

			if ( !m_bIsActive && !m_bShutDown )
			{
				if ( FAILED ( m_pWnd->FrameMove3DEnvironment() ) )
					m_pWnd->PostMessage ( WM_CLOSE, 0, 0 );
			}
		}
		else
		{
			if ( m_bIsActive )
			{
				if ( FAILED ( m_pWnd->Render3DEnvironment() ) )
					m_pWnd->PostMessage ( WM_CLOSE, 0, 0 );
			}
		}		
	}

	ExitInstance ();
	return static_cast<int>(msg.wParam);

	//while(1)
	//{
	//	if ( m_bShutDown == TRUE )
	//	{
	//		ExitInstance ();
	//		return 0;
	//	}
	//
	//	if ( PeekMessage ( &msg, NULL, 0, 0, PM_NOREMOVE ) )
	//	{
	//		if ( GetMessage ( &msg, NULL, 0, 0 ) == FALSE )
	//		{
	//			ExitInstance ();
	//			return static_cast<int>(msg.wParam);
	//		}
	//		
	//		TranslateMessage (&msg);
	//		DispatchMessage (&msg);
	//	}
	//	else
	//	{
	//		if ( m_bIsActive == TRUE )
	//		{
	//			if ( m_pWnd )
	//			{
	//				if ( FAILED ( m_pWnd->Render3DEnvironment() ) )
	//					m_pWnd->PostMessage ( WM_CLOSE, 0, 0 );
	//			}
	//		}
	//		else
	//		{
	//			if ( m_pWnd )
	//			{
	//				if ( FAILED ( m_pWnd->FrameMove3DEnvironment() ) )
	//					m_pWnd->PostMessage ( WM_CLOSE, 0, 0 );
	//			}
	//			//WaitMessage();
	//		}
	//	}
	//}
}

void CBasicApp::SetActive ( BOOL bActive )
{
	m_bIsActive = bActive;
	m_bRedrawScreen = bActive;
}

void CBasicApp::ErrorMsgByNP( DWORD dwResult )
{
	TCHAR msg[256]={0};
	LPCSTR lpszMsg;

	// °Æ6. ¡÷ø‰ø°∑Øƒ⁄µÂ°Ø∏¶ ¬¸¡∂«œø© ªÛ»≤ø° ∏¬¥¬ ∏ﬁΩ√¡ˆ∏¶ √‚∑¬«ÿ¡›¥œ¥Ÿ.
	switch (dwResult)
	{
	case NPGAMEMON_ERROR_EXIST:
		lpszMsg = ID2GAMEEXTEXT( "NPGAMEMON_ERROR_EXIST" );
		break;
	case NPGAMEMON_ERROR_GAME_EXIST:
		lpszMsg = ID2GAMEEXTEXT( "NPGAMEMON_ERROR_GAME_EXIST" );
		break;
	case NPGAMEMON_ERROR_INIT:
		lpszMsg = ID2GAMEEXTEXT( "NPGAMEMON_ERROR_INIT" );
		break;
	case NPGAMEMON_ERROR_AUTH_GAMEGUARD:
	case NPGAMEMON_ERROR_NFOUND_GG:
	case NPGAMEMON_ERROR_AUTH_INI:
	case NPGAMEMON_ERROR_NFOUND_INI:
		lpszMsg = ID2GAMEEXTEXT( "NPGAMEMON_ERROR_AUTH_GAMEGUARD" );
		break;
	case NPGAMEMON_ERROR_CRYPTOAPI:
		lpszMsg = ID2GAMEEXTEXT( "NPGAMEMON_ERROR_CRYPTOAPI" );
		break;
	case NPGAMEMON_ERROR_EXECUTE:
		lpszMsg = ID2GAMEEXTEXT( "NPGAMEMON_ERROR_EXECUTE" );
		break;
	case NPGAMEMON_ERROR_ILLEGAL_PRG:
		lpszMsg = ID2GAMEEXTEXT( "NPGAMEMON_ERROR_ILLEGAL_PRG" );
		break;
	case NPGMUP_ERROR_ABORT:
		lpszMsg = ID2GAMEEXTEXT( "NPGMUP_ERROR_ABORT" );
		break;
	case NPGMUP_ERROR_CONNECT:
	case NPGMUP_ERROR_DOWNCFG:
		lpszMsg = ID2GAMEEXTEXT( "NPGMUP_ERROR_CONNECT" );
		break;
	case NPGMUP_ERROR_AUTH:
		lpszMsg = ID2GAMEEXTEXT( "NPGMUP_ERROR_AUTH" );
		break;
	case NPGAMEMON_ERROR_NPSCAN:
		lpszMsg = ID2GAMEEXTEXT( "NPGAMEMON_ERROR_NPSCAN" );
		break;
	default:
		// Display relevant messages.
		lpszMsg = ID2GAMEEXTEXT( "NPGAMEMON_ERROR_DEFAULT" );
		break;
	}

	wsprintf(msg, _T("GameGuard Execute Error : %lu"), dwResult);
	MessageBox(NULL, lpszMsg, msg, MB_OK);
}
//CALLER CODES HERE EDUJ HACKSHIELD APPLICATION
int __stdcall AhnHS_Callback(long lCode, long lParamSize, void* pParam)
{
	TCHAR msg[128]={0};
	LPCTSTR lpszMsg( NULL );
	bool bAppExit( false );
	switch(lCode)
	{
		//Engine Callback
		case AHNHS_ENGINE_DETECT_GAME_HACK:
		{
			bAppExit = true;
			_stprintf(msg, _T("Game Hack found\n%s"), (char*)pParam);
            DxGlobalStage::GetInstance().CloseGame( msg );

			break;
		}
		case AHNHS_ENGINE_DETECT_WINDOWED_HACK:
		{
			//ShowMsgAndExitWithTimer(_T("Windowed Hack found."));

			break;
		}
		case AHNHS_ACTAPC_DETECT_SPEEDHACK:
		{
		bAppExit = true;
		_stprintf(msg, _T("Game Hack found\n%s"), (char*)pParam);
        DxGlobalStage::GetInstance().CloseGame( msg );
			break;
		}

		
		case AHNHS_ACTAPC_DETECT_KDTRACE:	
		case AHNHS_ACTAPC_DETECT_KDTRACE_CHANGED:
		{
			bAppExit = true;
			_stprintf(msg, _T("AHNHS_ACTAPC_DETECT_KDTRACE_CHANGED"), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
		}
		
		case AHNHS_ACTAPC_DETECT_AUTOMACRO:
		{
			bAppExit = true;
			_stprintf(msg, _T("AHNHS_ACTAPC_DETECT_AUTOMACRO"), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );

			break;
		}

		case AHNHS_ACTAPC_DETECT_ABNORMAL_FUNCTION_CALL:
		{
			bAppExit = true;
			_stprintf(msg, _T("Detect Abnormal Memory Access\n%s"), (char*)pParam);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
		}
		case AHNHS_ACTAPC_DETECT_ABNORMAL_MEMORY_ACCESS:
		{
			bAppExit = true;
			_stprintf(msg, _T("Detect Memory Access\n%s"), (char*)pParam);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
		}

		
		case AHNHS_ACTAPC_DETECT_AUTOMOUSE:
		 {
			bAppExit = true;
			_stprintf(msg, _T("HackShield DETECT_AUTOMOUSE."), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
		case AHNHS_ACTAPC_DETECT_DRIVERFAILED:
			{
			bAppExit = true;
			_stprintf(msg, _T("HackShield DETECT_DRIVERFAILED."), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
		case AHNHS_ACTAPC_DETECT_HOOKFUNCTION:
			{
			bAppExit = true;;
			_stprintf(msg, _T("HackShield Detect D3D Hack. (%s)"), (char*)pParam);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
		case AHNHS_ACTAPC_DETECT_MESSAGEHOOK:
			{
			bAppExit = true;
			_stprintf(msg, _T("HackShield DETECT_MESSAGEHOOK."), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
		case AHNHS_ACTAPC_DETECT_MODULE_CHANGE:
			{
			bAppExit = true;
			_stprintf(msg, _T("HackShield DETECT_MODULE_CHANGE."), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
		case AHNHS_ACTAPC_DETECT_ENGINEFAILED:
			{
			bAppExit = true;
			_stprintf(msg, _T("HackShield DETECT_ENGINEFAILED."), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
		case AHNHS_ACTAPC_DETECT_CODEMISMATCH:
			{
			bAppExit = true;
			_stprintf(msg, _T("HackShield CODEMISMATCH."), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
					case AHNHS_ACTAPC_DETECT_MEM_MODIFY_FROM_LMP:
					case AHNHS_ACTAPC_DETECT_LMP_FAILED:
			{
			bAppExit = true;
			_stprintf(msg, _T("HackShield Detect memory modify."), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
            case AHNHS_ACTAPC_DETECT_ABNORMAL_HACKSHIELD_STATUS:
			{
			bAppExit = true;
			if (lCode != HS_ERR_ALREADY_GAME_STARTED)
			{
			bAppExit = true;
			_stprintf(msg, _T("HackShield Service already started by other game"), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
			else
            {
		    bAppExit = true;
			_stprintf(msg, _T("HackShield Service Error"), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
			}
			}
		case AHNHS_ACTAPC_DETECT_PROTECTSCREENFAILED:
		{
			bAppExit = true;
			_stprintf(msg, _T("HackShield PROTECTSCREENFAILED."), lCode);
            DxGlobalStage::GetInstance().CloseGame( msg );
			break;
		}

	}
	return 1;
}
BOOL CBasicApp::HS_StartService()
{
	TCHAR msg[128]={0};
	int		nRet;

	nRet = _AhnHS_StartService();

	if (nRet != HS_ERR_OK)
     { 
		 switch ( nRet )
		{ 
         case HS_ERR_START_ENGINE_FAILED: 
         case HS_ERR_DRV_FILE_CREATE_FAILED:
         case HS_ERR_REG_DRV_FILE_FAILED:
         case HS_ERR_START_DRV_FAILED:
         default: 			 
			 _stprintf( msg, _T("A problem occurred in the hack prevention feature.(%x)"), nRet ); 
		     DxGlobalStage::GetInstance().CloseGame( msg );
		 break; 
		} 
		bStart = TRUE;
		DxGlobalStage::GetInstance().CloseGame( msg );
		return FALSE; 
	 }

   return TRUE;

}
BOOL CBasicApp::HS_InitializeService()
{
	TCHAR	*pEnd = NULL;
	TCHAR	szFullFileName[MAX_PATH] = { 0, };
	TCHAR msg[128]={0};
	LPCTSTR lpszMsg( NULL );
	int		nRet;
    TCHAR szFullFilePath[MAX_PATH]={0,};
	DWORD dwRet;

	//g_dwMainThreadID = GetCurrentThreadId();
	LoadString(NULL, 103, szTitle, 500);
	GetModuleFileName(NULL, szFullFileName, MAX_PATH);
	pEnd = _tcsrchr( szFullFileName, _T('\\')) + 1;
	if (!pEnd)
	{
		return FALSE;	
	}
	*pEnd = _T('\0');

	_stprintf(g_szIniPath, _T("%s"), szFullFileName);				
	_stprintf(g_szHShieldPath, _T("%s\\HackShield"), szFullFileName);
	_tcscat(szFullFileName, _T("\\HackShield\\EhSvc.dll"));	


	    nRet = _AhnHS_Initialize(szFullFileName, AhnHS_Callback, 
		1000,
		"B228F2916A48AC24", 
		AHNHS_CHKOPT_ALL
		|AHNHS_SELFDESTRUCTION_RATIO_FAST
		|AHNHS_DISPLAY_HACKSHIELD_TRAYICON
		|AHNHS_DISPLAY_HACKSHIELD_LOGO
		|AHNHS_CHKOPT_LOADLIBRARY
		|AHNHS_CHKOPT_PROTECT_D3DX
		|AHNHS_CHKOPT_LOCAL_MEMORY_PROTECTION
		|AHNHS_ALLOW_SVCHOST_OPENPROCESS
		|AHNHS_ALLOW_LSASS_OPENPROCESS
		|AHNHS_ALLOW_CSRSS_OPENPROCESS
		|AHNHS_DONOT_TERMINATE_PROCESS
		|AHNHS_CHKOPT_PROTECTSCREEN
		|AHNHS_CHKOPT_SELF_DESTRUCTION,
		AHNHS_SPEEDHACK_SENSING_RATIO_HIGHEST);

	if (nRet != HS_ERR_OK)
     { 
		 switch ( nRet )
		{ 
         case HS_ERR_COMPATIBILITY_MODE_RUNNING:
         case HS_ERR_NEED_ADMIN_RIGHTS:
         case HS_ERR_INVALID_FILES: 
         case HS_ERR_INIT_DRV_FAILED: 
		 case HS_ERR_DEBUGGER_DETECT: 
         case HS_ERR_NOT_INITIALIZED:
         default: 			 
			 _stprintf( msg, _T("A problem occurred in the hack prevention feature.(%x)"), nRet ); 
			 DxGlobalStage::GetInstance().CloseGame( msg );
		 break; 
		}
        // this is where the trick started! HEHE		
		bInitialize = TRUE;
		DxGlobalStage::GetInstance().CloseGame( msg );
		return FALSE; 
	 } 

	     return TRUE;
}