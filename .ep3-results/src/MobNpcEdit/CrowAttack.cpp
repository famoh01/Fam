// CrowAttack.cpp : implementation file
//

#include "stdafx.h"
#include "MobNpcEdit.h"
#include "CrowAttack.h"
#include "GLOGIC.h"
#include "DxEffcharData.h"
#include "EtcFunction.h"
#include "GLCrowData.h"
#include "SheetWithTab.h"
#include ".\crowattack.h"
#include "../EngineLib/Common/StringUtils.h"

std::string strCrowAttPage[EMCROWATTPAGE_SIZE] =
{
	"Crow Attack 00",
	"Crow Attack 01",
	"Crow Attack 02",
	//"Crow Attack 03",
	//"Crow Attack 04",
};

std::string strCrowSkillTar[CROWSKTAR_SIZE] =
{
	"CROW OUR",
	"CROW ENEMY",
};

// CCrowAttack dialog

IMPLEMENT_DYNAMIC(CCrowAttack, CPropertyPage)
CCrowAttack::CCrowAttack( LOGFONT logfont )
	: CPropertyPage(CCrowAttack::IDD),
	m_pFont ( NULL ),
	m_nAttPage (0)
{
	m_bDlgInit = FALSE;
	m_pCrow = NULL;
	m_pDummyCrow = new SCROWDATA;

	m_pFont = new CFont();
	m_pFont->CreateFontIndirect(&logfont);
}

CCrowAttack::~CCrowAttack()
{
	SAFE_DELETE ( m_pDummyCrow );
	SAFE_DELETE ( m_pFont );
}

void CCrowAttack::DoDataExchange(CDataExchange* pDX)
{
	CPropertyPage::DoDataExchange(pDX);
	DDX_Control(pDX, IDC_LIST_PATTERN, m_list_Pattern);
}


BEGIN_MESSAGE_MAP(CCrowAttack, CPropertyPage)
	ON_BN_CLICKED(IDC_BUTTON_CANCEL, OnBnClickedButtonCancel)
	ON_BN_CLICKED(IDC_BUTTON_OK, OnBnClickedButtonOk)
	ON_BN_CLICKED(IDC_BUTTON_PREV, OnBnClickedButtonPrev)
	ON_CBN_SELCHANGE(IDC_COMBO_ATT_BLOWTYPE, OnCbnSelchangeComboAttBlowtype)
	ON_BN_CLICKED(IDC_BUTTON_SELFBODY_FILE, OnBnClickedButtonSelfbodyFile)
	ON_BN_CLICKED(IDC_BUTTON_TARBODY_FILE, OnBnClickedButtonTarbodyFile)
	ON_BN_CLICKED(IDC_BUTTON_TARORI_FILE, OnBnClickedButtonTaroriFile)
	ON_BN_CLICKED(IDC_BUTTON_ATT_PREV, OnBnClickedButtonAttPrev)
	ON_BN_CLICKED(IDC_BUTTON_ATT_NEXT, OnBnClickedButtonAttNext)
	ON_BN_CLICKED(IDC_BUTTON1, OnBnClickedButton1)
	ON_BN_CLICKED(IDC_BUTTON_PATTERN_EDIT, OnBnClickedButtonPatternEdit)
	ON_BN_CLICKED(IDC_BUTTON_PATTERN_OK, OnBnClickedButtonPatternOk)
	ON_NOTIFY(NM_DBLCLK, IDC_LIST_PATTERN, OnNMDblclkListPattern)
END_MESSAGE_MAP()


// CCrowAttack message handlers

BOOL CCrowAttack::OnInitDialog()
{
	CPropertyPage::OnInitDialog();

	m_pSheetTab->ChangeDialogFont( this, m_pFont, CDF_TOPLEFT );

	RECT rectCtrl;
	LONG lnWidth;
	LV_COLUMN lvColumn;

	m_list_Pattern.SetExtendedStyle ( m_list_Pattern.GetExtendedStyle() | LVS_EX_FULLROWSELECT | LVS_EX_GRIDLINES );
	m_list_Pattern.GetClientRect ( &rectCtrl );
	lnWidth = rectCtrl.right - rectCtrl.left;

	const int nColumnCount = 4;	
	char* szColumnName1[nColumnCount] = { "No", "Rate", "Action", "AttackSet" };
	int nColumnWidthPercent1[nColumnCount] = { 15, 18, 50, 17 };

	for ( int i = 0; i < nColumnCount; i++ )
	{		
		lvColumn.mask = LVCF_FMT | LVCF_SUBITEM | LVCF_TEXT | LVCF_WIDTH;
		lvColumn.fmt = LVCFMT_LEFT;
		lvColumn.pszText = szColumnName1[i];
		lvColumn.iSubItem = i;
		lvColumn.cx = ( lnWidth*nColumnWidthPercent1[i] ) / 100;
		m_list_Pattern.InsertColumn (i, &lvColumn );
	}

	m_bDlgInit = TRUE;

    InitDefaultCtrls ();
	UpdateCrows ( m_nAttPage );

	return TRUE;
}

void CCrowAttack::OnBnClickedButtonCancel()
{
	// TODO: Add your control notification handler code here
	m_pCrow = NULL;
	m_pSheetTab->ActiveCrowTreePage();
}

void CCrowAttack::OnBnClickedButtonOk()
{
	// TODO: Add your control notification handler code here
	if( !InverseUpdateCrows( m_nAttPage ) ) return;

	SCROWDATA* sCrowNode;
	sCrowNode = m_pDummyCrow;

	GLCrowDataMan::GetInstance().InsertCrowData( m_pDummyCrow->m_sBasic.sNativeID, sCrowNode );
	
	m_pCrow = NULL;
	m_pSheetTab->ActiveCrowTreePage();
}

void CCrowAttack::InitAllCrow ()
{
	m_pCrow = NULL;
}

BOOL CCrowAttack::SetCrow ( SCROWDATA* pCrow )
{
	if ( m_pCrow )
	{
		return FALSE;
	}

	m_pCrow = pCrow;

	//	더미로 가져가기
	m_pDummyCrow = m_pCrow;

	if ( m_bDlgInit ) 
	{
		InitDefaultCtrls ();
		UpdateCrows ( m_nAttPage );		
	}
	
	return TRUE;
}

void CCrowAttack::UpdateCrows ( int nAttPage )
{

	SetWin_Text ( this, IDC_EDIT_EMMAXATTACK, strCrowAttPage[nAttPage].c_str() );
	SetWin_Check ( this, IDC_CHECK_ATT_USE, m_pDummyCrow->m_sCrowAttack[nAttPage].bUsed );

	SetWin_Combo_Sel ( this, IDC_COMBO_ATT_RGTYPE, COMMENT::ATTACK_RGTYPE[m_pDummyCrow->m_sCrowAttack[nAttPage].emAttRgType] );
	SetWin_Num_int ( this, IDC_EDIT_ATT_RANGE, m_pDummyCrow->m_sCrowAttack[nAttPage].wRange );

	SetWin_Num_int ( this, IDC_EDIT_ATT_HITHIGH, m_pDummyCrow->m_sCrowAttack[nAttPage].sDamage.wHigh );
	SetWin_Num_int ( this, IDC_EDIT_ATT_HITLOW, m_pDummyCrow->m_sCrowAttack[nAttPage].sDamage.wLow );

	SetWin_Num_float ( this, IDC_EDIT_ATT_DELAY, m_pDummyCrow->m_sCrowAttack[nAttPage].fDelay );

	SetWin_Num_int ( this, IDC_EDIT_ATT_SP, m_pDummyCrow->m_sCrowAttack[nAttPage].wUse_SP );

	SetWin_Num_int ( this, IDC_EDIT_ATT_SKILLMID, m_pDummyCrow->m_sCrowAttack[nAttPage].skill_id.wMainID );
	SetWin_Num_int ( this, IDC_EDIT_ATT_SKILLSID, m_pDummyCrow->m_sCrowAttack[nAttPage].skill_id.wSubID );
	SetWin_Num_int ( this, IDC_EDIT_ATT_SKILL_LVL, m_pDummyCrow->m_sCrowAttack[nAttPage].skill_lev );
	SetWin_Combo_Sel ( this, IDC_COMBO_ATT_SKILL_TAR, strCrowSkillTar[m_pDummyCrow->m_sCrowAttack[nAttPage].skill_tar] );

	BOOL bSTATE_BLOW = ( m_pDummyCrow->m_sCrowAttack[nAttPage].emBLOW_TYPE!=EMBLOW_NONE );
	BOOL bBLOW_VAR1(TRUE), bBLOW_VAR2(TRUE);
	const char *szBLOW_VAR1 = COMMENT::BLOW_VAR1[m_pDummyCrow->m_sCrowAttack[nAttPage].emBLOW_TYPE].c_str();
	const char *szBLOW_VAR2 = COMMENT::BLOW_VAR2[m_pDummyCrow->m_sCrowAttack[nAttPage].emBLOW_TYPE].c_str();

	if ( !strcmp(szBLOW_VAR1,COMMENT::BLOW_VAR1[EMBLOW_NONE].c_str()) )		bBLOW_VAR1 = FALSE;
	if ( !strcmp(szBLOW_VAR2,COMMENT::BLOW_VAR2[EMBLOW_NONE].c_str()) )		bBLOW_VAR2 = FALSE;

	SetWin_Enable ( this, IDC_EDIT_ATT_BLOWLIFE, bSTATE_BLOW );
	SetWin_Enable ( this, IDC_EDIT_ATT_BLOWPERCNT, bSTATE_BLOW );

	SetWin_Text ( this, IDC_STATIC_BLOWVAR1, szBLOW_VAR1 );
	SetWin_Text ( this, IDC_STATIC_BLOWVAR2, szBLOW_VAR2 );

	SetWin_Enable ( this, IDC_EDIT_ATT_BLOWVAL1, bBLOW_VAR1 );
	SetWin_Enable ( this, IDC_EDIT_ATT_BLOWVAL2, bBLOW_VAR2 );

	SetWin_Combo_Sel ( this, IDC_COMBO_ATT_BLOWTYPE, COMMENT::BLOW[m_pDummyCrow->m_sCrowAttack[nAttPage].emBLOW_TYPE] );
	SetWin_Num_float ( this, IDC_EDIT_ATT_BLOWLIFE, m_pDummyCrow->m_sCrowAttack[nAttPage].fBLOW_LIFE );
	SetWin_Num_float ( this, IDC_EDIT_ATT_BLOWPERCNT, m_pDummyCrow->m_sCrowAttack[nAttPage].fBLOW_RATE );
	SetWin_Num_float ( this, IDC_EDIT_ATT_BLOWVAL1, m_pDummyCrow->m_sCrowAttack[nAttPage].fBLOW_VAR1 );
	SetWin_Num_float ( this, IDC_EDIT_ATT_BLOWVAL2, m_pDummyCrow->m_sCrowAttack[nAttPage].fBLOW_VAR2 );

	SetWin_Text ( this, IDC_EDIT_SELFBODY_FILE, m_pDummyCrow->m_sCrowAttack[nAttPage].strSelfBodyEffect.c_str() );
	SetWin_Text ( this, IDC_EDIT_TARBODY_FILE, m_pDummyCrow->m_sCrowAttack[nAttPage].strTargBodyEffect.c_str() );
	SetWin_Text ( this, IDC_EDIT_TARORI_FILE, m_pDummyCrow->m_sCrowAttack[nAttPage].strTargetEffect.c_str() );

	//v7 Animation -- SeiferXIII Theory 12/5/12
	SetWin_Text ( this, IDC_EDIT_ANIFILE, m_pDummyCrow->m_sCrowAttack[nAttPage].strAniFile.c_str());

	InitMobPattern ();
	SetReadMode();

}

bool CCrowAttack::InverseUpdateCrows ( int nAttPage )
{
	//m_pDummyCrow->m_sCrowAttack[nAttPage] =  GetWin_Text ( this, IDC_EDIT_EMMAXATTACK );
	m_pDummyCrow->m_sCrowAttack[nAttPage].bUsed = GetWin_Check ( this, IDC_CHECK_ATT_USE );

	m_pDummyCrow->m_sCrowAttack[nAttPage].emAttRgType = static_cast<EMATT_RGTYPE> ( GetWin_Combo_Sel ( this, IDC_COMBO_ATT_RGTYPE ) );
	m_pDummyCrow->m_sCrowAttack[nAttPage].wRange = GetWin_Num_int ( this, IDC_EDIT_ATT_RANGE );

	m_pDummyCrow->m_sCrowAttack[nAttPage].sDamage.wHigh = GetWin_Num_int ( this, IDC_EDIT_ATT_HITHIGH );
	m_pDummyCrow->m_sCrowAttack[nAttPage].sDamage.wLow = GetWin_Num_int ( this, IDC_EDIT_ATT_HITLOW );

	m_pDummyCrow->m_sCrowAttack[nAttPage].fDelay = GetWin_Num_float ( this, IDC_EDIT_ATT_DELAY );

	m_pDummyCrow->m_sCrowAttack[nAttPage].wUse_SP = GetWin_Num_int ( this, IDC_EDIT_ATT_SP );

	m_pDummyCrow->m_sCrowAttack[nAttPage].skill_id.wMainID = GetWin_Num_int ( this, IDC_EDIT_ATT_SKILLMID );
	m_pDummyCrow->m_sCrowAttack[nAttPage].skill_id.wSubID = GetWin_Num_int ( this, IDC_EDIT_ATT_SKILLSID );
	m_pDummyCrow->m_sCrowAttack[nAttPage].skill_lev = GetWin_Num_int ( this, IDC_EDIT_ATT_SKILL_LVL );
	m_pDummyCrow->m_sCrowAttack[nAttPage].skill_tar = (EMCROWSKTAR) GetWin_Combo_Sel ( this, IDC_COMBO_ATT_SKILL_TAR );

	m_pDummyCrow->m_sCrowAttack[nAttPage].emBLOW_TYPE = static_cast<EMSTATE_BLOW> ( GetWin_Combo_Sel ( this, IDC_COMBO_ATT_BLOWTYPE ) );
	m_pDummyCrow->m_sCrowAttack[nAttPage].fBLOW_LIFE = GetWin_Num_float ( this, IDC_EDIT_ATT_BLOWLIFE );
	m_pDummyCrow->m_sCrowAttack[nAttPage].fBLOW_RATE = GetWin_Num_float ( this, IDC_EDIT_ATT_BLOWPERCNT );
	m_pDummyCrow->m_sCrowAttack[nAttPage].fBLOW_VAR1 = GetWin_Num_float ( this, IDC_EDIT_ATT_BLOWVAL1 );
	m_pDummyCrow->m_sCrowAttack[nAttPage].fBLOW_VAR2 = GetWin_Num_float ( this, IDC_EDIT_ATT_BLOWVAL2 );

	m_pDummyCrow->m_sCrowAttack[nAttPage].strSelfBodyEffect = GetWin_Text ( this, IDC_EDIT_SELFBODY_FILE ).GetString();
	m_pDummyCrow->m_sCrowAttack[nAttPage].strTargBodyEffect = GetWin_Text ( this, IDC_EDIT_TARBODY_FILE ).GetString();
	m_pDummyCrow->m_sCrowAttack[nAttPage].strTargetEffect = GetWin_Text ( this, IDC_EDIT_TARORI_FILE ).GetString();

	m_pDummyCrow->m_sCrowAttack[nAttPage].strAniFile = GetWin_Text( this, IDC_EDIT_ANIFILE );


	return TRUE;
}

void CCrowAttack::OnBnClickedButtonPrev()
{
	// TODO: Add your control notification handler code here
	if( !InverseUpdateCrows( m_nAttPage ) ) return;

	SCROWDATA* sCrowNode;
	sCrowNode = m_pDummyCrow;

	GLCrowDataMan::GetInstance().InsertCrowData ( m_pDummyCrow->m_sBasic.sNativeID, sCrowNode );

	m_pSheetTab->ActiveCrowDataPage ( m_CallPage, m_pCrow );
	m_pCrow = NULL;
}

void CCrowAttack::InitDefaultCtrls()
{
	GetDlgItem ( IDC_BUTTON_NEXT )->EnableWindow ( FALSE );

	//GetDlgItem ( IDC_BUTTON_ATT_PREV )->EnableWindow ( TRUE );
	//GetDlgItem ( IDC_BUTTON_ATT_NEXT )->EnableWindow ( TRUE );

	SetWin_Combo_Init ( this, IDC_COMBO_ATT_RGTYPE, COMMENT::ATTACK_RGTYPE, EMATT_SIZE );
	SetWin_Combo_Init ( this, IDC_COMBO_ATT_BLOWTYPE, COMMENT::BLOW, EMBLOW_SIZE );

	SetWin_Combo_Init ( this, IDC_COMBO_PATTERN_ACT, COMMENT::szCROWACT_UP, EMCROWACT_UP_NSIZE );
	SetWin_Combo_Init ( this, IDC_COMBO_ATT_SKILL_TAR, strCrowSkillTar, CROWSKTAR_SIZE );
}

void CCrowAttack::OnCbnSelchangeComboAttBlowtype()
{
	// TODO: Add your control notification handler code here
	m_pDummyCrow->m_sCrowAttack[m_nAttPage].emBLOW_TYPE = static_cast<EMSTATE_BLOW> ( GetWin_Combo_Sel ( this, IDC_COMBO_ATT_BLOWTYPE ) );

	BOOL bSTATE_BLOW = ( m_pDummyCrow->m_sCrowAttack[m_nAttPage].emBLOW_TYPE!=EMBLOW_NONE );
	BOOL bBLOW_VAR1(TRUE), bBLOW_VAR2(TRUE);
	const char *szBLOW_VAR1 = COMMENT::BLOW_VAR1[m_pDummyCrow->m_sCrowAttack[m_nAttPage].emBLOW_TYPE].c_str();
	const char *szBLOW_VAR2 = COMMENT::BLOW_VAR2[m_pDummyCrow->m_sCrowAttack[m_nAttPage].emBLOW_TYPE].c_str();

	if ( !strcmp(szBLOW_VAR1,COMMENT::BLOW_VAR1[EMBLOW_NONE].c_str()) )		bBLOW_VAR1 = FALSE;
	if ( !strcmp(szBLOW_VAR2,COMMENT::BLOW_VAR2[EMBLOW_NONE].c_str()) )		bBLOW_VAR2 = FALSE;

	SetWin_Enable ( this, IDC_EDIT_ATT_BLOWLIFE, bSTATE_BLOW );
	SetWin_Enable ( this, IDC_EDIT_ATT_BLOWPERCNT, bSTATE_BLOW );

	SetWin_Text ( this, IDC_STATIC_BLOWVAR1, szBLOW_VAR1 );
	SetWin_Text ( this, IDC_STATIC_BLOWVAR2, szBLOW_VAR2 );

	SetWin_Enable ( this, IDC_EDIT_ATT_BLOWVAL1, bBLOW_VAR1 );
	SetWin_Enable ( this, IDC_EDIT_ATT_BLOWVAL2, bBLOW_VAR2 );

	SetReadMode();
}

void CCrowAttack::LoadBodyEffFile ( int nID )
{
	CString szFilter = "Effect File (*.effskin_a)|*.effskin_a|";

	CFileDialog dlg(TRUE,".effskin_a",NULL,OFN_HIDEREADONLY|OFN_OVERWRITEPROMPT, szFilter,
		(CCrowAttack*)this);

	dlg.m_ofn.lpstrInitialDir = DxEffcharDataMan::GetInstance().GetPath();
	if ( dlg.DoModal() == IDOK )
	{
		SetWin_Text ( this, nID, dlg.GetFileName().GetString() );
	}
}

void CCrowAttack::OnBnClickedButtonSelfbodyFile()
{
	// TODO: Add your control notification handler code here
	LoadBodyEffFile ( IDC_EDIT_SELFBODY_FILE );
}

void CCrowAttack::OnBnClickedButtonTarbodyFile()
{
	// TODO: Add your control notification handler code here
	LoadBodyEffFile ( IDC_EDIT_TARBODY_FILE );
}

void CCrowAttack::OnBnClickedButtonTaroriFile()
{
	// TODO: Add your control notification handler code here
	CString szFilter = "Effect File (*.egp)|*.egp|";

	CFileDialog dlg(TRUE,".egp",NULL,OFN_HIDEREADONLY|OFN_OVERWRITEPROMPT, szFilter,
		(CCrowAttack*)this);

	dlg.m_ofn.lpstrInitialDir = DxEffcharDataMan::GetInstance().GetPath();
	if ( dlg.DoModal() == IDOK )
	{
		SetWin_Text ( this, IDC_EDIT_TARORI_FILE, dlg.GetFileName().GetString() );
	}
}

void CCrowAttack::SetReadMode()
{
//  읽기전용 모드일때만 실행한다. 
//  리소스 추가시 수정 요망 
#ifdef READTOOL_PARAM

	const int nSkipNum = 4;
	const int nSkipID[nSkipNum] = { IDC_BUTTON_PREV, IDC_BUTTON_NEXT, IDC_BUTTON_CANCEL, IDC_BUTTON_OK };

	int nID = 0;
	bool bOK = false;

	CWnd* pChildWnd = GetWindow(GW_CHILD);

	while (pChildWnd)
	{
		bOK = false;
		nID = pChildWnd->GetDlgCtrlID();	

		for ( int i = 0; i < nSkipNum; ++i )
		{
			if ( nID == nSkipID[i] )
			{
				bOK = true;	
				break;
			}
		}

		if ( !bOK )	pChildWnd->EnableWindow( FALSE );

		pChildWnd = pChildWnd->GetWindow(GW_HWNDNEXT);
	}
#endif
}

void CCrowAttack::OnBnClickedButtonAttPrev()
{
	// TODO: Add your control notification handler code here
	if ( m_nAttPage <=0 )	return;
	InverseUpdateCrows ( m_nAttPage );
	m_nAttPage--;
	UpdateCrows ( m_nAttPage );
}

void CCrowAttack::OnBnClickedButtonAttNext()
{
	// TODO: Add your control notification handler code here
	InverseUpdateCrows ( m_nAttPage );
	m_nAttPage++;
	if ( m_nAttPage >= EMCROWATTPAGE_SIZE )	m_nAttPage--;
	UpdateCrows ( m_nAttPage );
}

void CCrowAttack::InitMobPattern ()
{
	m_list_Pattern.DeleteAllItems();

	int iPatternSize = (int)m_pDummyCrow->m_sAction.m_vecPatternList.size();
	char szTempChar[256];

	for ( int i = 0; i < iPatternSize; i++ )
	{
		SCROWPATTERN sPattern = m_pDummyCrow->m_sAction.m_vecPatternList[i];

		sprintf( szTempChar, "%d", i );
		m_list_Pattern.InsertItem( i, szTempChar );
		sprintf( szTempChar, "%.2f%%", sPattern.m_fPatternDNRate );
		m_list_Pattern.SetItemText( i, 1, szTempChar );
		sprintf( szTempChar, "%s", COMMENT::szCROWACT_UP[sPattern.m_emActPattern].c_str() );
		m_list_Pattern.SetItemText( i, 2, szTempChar );
		sprintf( szTempChar, "%d", sPattern.m_dwPatternAttackSet );
		m_list_Pattern.SetItemText( i, 3, szTempChar );
	}

	GetDlgItem ( IDC_COMBO_PATTERN_ACT )->EnableWindow ( FALSE );
	GetDlgItem ( IDC_EDIT_PATTERN_RATE )->EnableWindow ( FALSE );
	GetDlgItem ( IDC_EDIT_PATTERN_ATT )->EnableWindow ( FALSE );
	GetDlgItem ( IDC_BUTTON_PATTERN_OK )->EnableWindow ( FALSE );
	GetDlgItem ( IDC_BUTTON_PATTERN_EDIT )->EnableWindow ( FALSE );
}
void CCrowAttack::OnBnClickedButton1()
{
	// TODO: Add your control notification handler code here
	if ( m_pDummyCrow->m_sAction.m_vecPatternList.size() >= 10 )
	{
		MessageBox( "Cant add more than 10" );
		return;
	}

	GetDlgItem ( IDC_COMBO_PATTERN_ACT )->EnableWindow ( TRUE );
	GetDlgItem ( IDC_EDIT_PATTERN_RATE )->EnableWindow ( TRUE );
	GetDlgItem ( IDC_EDIT_PATTERN_ATT )->EnableWindow ( TRUE );
	GetDlgItem ( IDC_BUTTON_PATTERN_OK )->EnableWindow ( TRUE );

}

void CCrowAttack::OnBnClickedButtonPatternEdit()
{
	// TODO: Add your control notification handler code here
	if ( m_pDummyCrow->m_sAction.m_vecPatternList.size() >= 10 )
	{
		MessageBox( "Cant add more than 10" );
		return;
	}

	int nSelect = m_list_Pattern.GetNextItem(-1, LVNI_ALL | LVNI_SELECTED);
	if( nSelect == -1 ) return;

	m_pDummyCrow->m_sAction.m_vecPatternList.erase ( m_pDummyCrow->m_sAction.m_vecPatternList.begin()+nSelect );

	SCROWPATTERN sPattern = m_pDummyCrow->m_sAction.m_vecPatternList[nSelect];

	sPattern.m_emActPattern = (EMCROWACT_UP) GetWin_Combo_Sel ( this, IDC_COMBO_PATTERN_ACT );
	sPattern.m_fPatternDNRate = GetWin_Num_float ( this, IDC_EDIT_PATTERN_RATE );
	sPattern.m_dwPatternAttackSet = (DWORD) GetWin_Num_int ( this, IDC_EDIT_PATTERN_ATT );

	m_pDummyCrow->m_sAction.m_vecPatternList.push_back ( sPattern );

	InitMobPattern ();
}

void CCrowAttack::OnBnClickedButtonPatternOk()
{
	// TODO: Add your control notification handler code here
	SCROWPATTERN sPattern = m_pDummyCrow->m_sAction.m_Pattern;
	sPattern.m_emActPattern = (EMCROWACT_UP) GetWin_Combo_Sel ( this, IDC_COMBO_PATTERN_ACT );
	sPattern.m_fPatternDNRate = GetWin_Num_float ( this, IDC_EDIT_PATTERN_RATE );
	sPattern.m_dwPatternAttackSet = (DWORD) GetWin_Num_int ( this, IDC_EDIT_PATTERN_ATT );

	m_pDummyCrow->m_sAction.m_vecPatternList.push_back ( sPattern );

	InitMobPattern ();
}

void CCrowAttack::OnNMDblclkListPattern(NMHDR *pNMHDR, LRESULT *pResult)
{
	// TODO: Add your control notification handler code here
	*pResult = 0;

	GetDlgItem ( IDC_COMBO_PATTERN_ACT )->EnableWindow ( TRUE );
	GetDlgItem ( IDC_EDIT_PATTERN_RATE )->EnableWindow ( TRUE );
	GetDlgItem ( IDC_EDIT_PATTERN_ATT )->EnableWindow ( TRUE );
	GetDlgItem ( IDC_BUTTON_PATTERN_EDIT )->EnableWindow ( TRUE );

	int nSelect = m_list_Pattern.GetNextItem(-1, LVNI_ALL | LVNI_SELECTED);
	if( nSelect == -1 ) return;

	SCROWPATTERN sPattern = m_pDummyCrow->m_sAction.m_vecPatternList[nSelect];

	SetWin_Combo_Sel ( this, IDC_COMBO_PATTERN_ACT, COMMENT::szCROWACT_UP[sPattern.m_emActPattern] );
	SetWin_Num_float ( this, IDC_EDIT_PATTERN_RATE, sPattern.m_fPatternDNRate );
	SetWin_Num_int ( this, IDC_EDIT_PATTERN_ATT, sPattern.m_dwPatternAttackSet );
}
