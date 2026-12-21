// CrowData.cpp : implementation file
//

#include "stdafx.h"
#include "MobNpcEdit.h"
#include "CrowData.h"
#include "GLOGIC.h"

#include "./NpcTalk/NpcDialogueSet.h"
#include "DxEffcharData.h"
#include "DxSkinCharData.h"

#include "EtcFunction.h"
#include "SheetWithTab.h"
#include "GLStringTable.h"

#include "GLPet.h"
#include ".\crowdata.h"


// CCrowData dialog

IMPLEMENT_DYNAMIC(CCrowData, CPropertyPage)
CCrowData::CCrowData( LOGFONT logfont )
	: CPropertyPage(CCrowData::IDD),
	m_pFont ( NULL )
{
	m_bDlgInit = FALSE;
	m_pCrow = NULL;
	m_pDummyCrow = new SCROWDATA;

	m_pFont = new CFont();
	m_pFont->CreateFontIndirect(&logfont);
}

CCrowData::~CCrowData()
{
	SAFE_DELETE ( m_pDummyCrow );
	SAFE_DELETE ( m_pFont );
}

void CCrowData::DoDataExchange(CDataExchange* pDX)
{
	CPropertyPage::DoDataExchange(pDX);
}


BEGIN_MESSAGE_MAP(CCrowData, CPropertyPage)
	ON_BN_CLICKED(IDC_BUTTON_CANCEL, OnBnClickedButtonCancel)
	ON_BN_CLICKED(IDC_BUTTON_OK, OnBnClickedButtonOk)
	ON_BN_CLICKED(IDC_BUTTON_NEXT, OnBnClickedButtonNext)
	ON_BN_CLICKED(IDC_BUTTON_CROW_ITEMFILE, OnBnClickedButtonCrowItemfile)
	ON_BN_CLICKED(IDC_BUTTON_CROW_QBOXFILE, OnBnClickedButtonCrowQboxfile)
	ON_BN_CLICKED(IDC_BUTTON_CROW_SKINFILE, OnBnClickedButtonCrowSkinfile)
	ON_BN_CLICKED(IDC_BUTTON_CROW_TALKFILE, OnBnClickedButtonCrowTalkfile)
	ON_BN_CLICKED(IDC_BUTTON_CROW_SALEFILE1, OnBnClickedButtonCrowSalefile1)
	ON_BN_CLICKED(IDC_BUTTON_CROW_SALEFILE2, OnBnClickedButtonCrowSalefile2)
	ON_BN_CLICKED(IDC_BUTTON_CROW_SALEFILE3, OnBnClickedButtonCrowSalefile3)
	ON_BN_CLICKED(IDC_BUTTON_CROW_BIRTHEFF, OnBnClickedButtonCrowBirtheff)
	ON_BN_CLICKED(IDC_BUTTON_CROW_KILLEFF, OnBnClickedButtonCrowKilleff)
	ON_BN_CLICKED(IDC_BUTTON_CROW_BLOWEFF, OnBnClickedButtonCrowBloweff)
	ON_EN_CHANGE(IDC_EDIT_CROW_NAME, OnEnChangeEditCrowName)
	ON_BN_CLICKED(IDC_CHECK_CROW_MOBLINK, OnBnClickedCheckCrowMoblink)
	ON_BN_CLICKED(IDC_CHECK_CROW_AUTODROP, OnBnClickedCheckCrowAutodrop)
END_MESSAGE_MAP()


// CCrowData message handlers

BOOL CCrowData::OnInitDialog()
{
	CPropertyPage::OnInitDialog();

	// TODO:  여기에 추가 초기화 작업을 추가합니다.
	m_pSheetTab->ChangeDialogFont( this, m_pFont, CDF_TOPLEFT );

	m_bDlgInit = TRUE;
	InitDefaultCtrls ();
	UpdateCrows ();

	SetReadMode();

	return TRUE;  // return TRUE unless you set the focus to a control
	// 예외: OCX 속성 페이지는 FALSE를 반환해야 합니다.
}

void CCrowData::OnBnClickedButtonCancel()
{
	// TODO: Add your control notification handler code here
	m_pCrow = NULL;
	m_pSheetTab->ActiveCrowTreePage();
}

void CCrowData::OnBnClickedButtonOk()
{
	// TODO: Add your control notification handler code here
	if ( !InverseUpdateCrows() )
	{		
		return;
	}

	SCROWDATA* sCrowNode;
	sCrowNode = m_pDummyCrow;

	GLCrowDataMan::GetInstance().InsertCrowData ( m_pDummyCrow->m_sBasic.sNativeID, sCrowNode );

	CString strTemp("");
	strTemp = GetWin_Text ( this, IDC_EDIT_CROW_NAME ).GetString();
	std::string szKey( m_pDummyCrow->m_sBasic.m_szName ), szName( strTemp );
	//GLStringTable::GetInstance().InsertString ( strKeyName, strName, GLStringTable::CROW );
	GLStringTable::GetInstance().InsertString ( szKey, szName, GLStringTable::CROW );

	m_pCrow = NULL;
	m_pSheetTab->ActiveCrowTreePage ();
}

void CCrowData::InitAllCrow ()
{
	m_pCrow = NULL;
}

BOOL CCrowData::SetCrow ( SCROWDATA* pCrow )
{
	if ( m_pCrow )
	{
		return FALSE;
	}

	m_pCrow = pCrow;

	m_pDummyCrow = m_pCrow;

	if ( m_bDlgInit ) 
	{
		InitDefaultCtrls ();
		UpdateCrows ();		
	}

	return TRUE;
}

void CCrowData::UpdateCrows ()
{
	int temp = 100;

	//CROW BASIC
	SetWin_Num_int ( this, IDC_EDIT_CROW_MID, m_pDummyCrow->m_sBasic.sNativeID.wMainID );
	SetWin_Num_int ( this, IDC_EDIT_CROW_SID, m_pDummyCrow->m_sBasic.sNativeID.wSubID );

	SetWin_Text ( this, IDC_EDIT_CROW_NAMECODE, m_pDummyCrow->m_sBasic.m_szName );
	SetWin_Text ( this, IDC_EDIT_CROW_NAME, m_pDummyCrow->GetName() );

	SetWin_Combo_Sel ( this, IDC_COMBO_CROW_TRIBE, COMMENT::TRIBE[m_pDummyCrow->m_sBasic.m_emTribe] );
	SetWin_Combo_Sel ( this, IDC_COMBO_CROW_TYPE, COMMENT::CROW[m_pDummyCrow->m_sBasic.m_emCrow] );
	SetWin_Combo_Sel ( this, IDC_COMBO_CROW_BRIGHT, COMMENT::BRIGHT[m_pDummyCrow->m_sBasic.m_emBright] );
	SetWin_Combo_Sel ( this, IDC_COMBO_CROW_PETTYPE, COMMENT::PET_TYPE[m_pDummyCrow->m_sBasic.m_emPetType] );

	//HP+MP+SP and Level
	SetWin_Num_int ( this, IDC_EDIT_CROW_LEVEL, m_pDummyCrow->m_sBasic.m_wLevel );
	SetWin_Num_int ( this, IDC_EDIT_CROW_HP, m_pDummyCrow->m_sBasic.m_dwHP );
	SetWin_Num_int ( this, IDC_EDIT_CROW_MP, m_pDummyCrow->m_sBasic.m_wMP );
	SetWin_Num_int ( this, IDC_EDIT_CROW_SP, m_pDummyCrow->m_sBasic.m_wSP );

	//HP+MP+SP Recovery & Gen Time crow
	SetWin_Num_int ( this, IDC_EDIT_CROW_GENTIME, m_pDummyCrow->m_sBasic.m_dwGenTime );
	SetWin_Num_float ( this, IDC_EDIT_CROW_HPREC, m_pDummyCrow->m_sBasic.m_fIncHP );
	SetWin_Num_float ( this, IDC_EDIT_CROW_MPREC, m_pDummyCrow->m_sBasic.m_fIncMP );
	SetWin_Num_float ( this, IDC_EDIT_CROW_SPREC, m_pDummyCrow->m_sBasic.m_fIncSP );

	//Attack & Defense
	SetWin_Num_int ( this, IDC_EDIT_CROW_AVOID, m_pDummyCrow->m_sBasic.m_wAvoidRate );
	SetWin_Num_int ( this, IDC_EDIT_CROW_VIEWRANGE, m_pDummyCrow->m_sBasic.m_wViewRange );
	SetWin_Num_int ( this, IDC_EDIT_CROW_HIT, m_pDummyCrow->m_sBasic.m_wHitRate );
	SetWin_Num_int ( this, IDC_EDIT_CROW_DEF, m_pDummyCrow->m_sBasic.m_wDefense );

	//Resist
	SetWin_Num_int ( this, IDC_EDIT_CROW_RESFIRE, m_pDummyCrow->m_sBasic.m_sResist.nFire );
	SetWin_Num_int ( this, IDC_EDIT_CROW_RESELE, m_pDummyCrow->m_sBasic.m_sResist.nElectric );
	SetWin_Num_int ( this, IDC_EDIT_CROW_RESSPI, m_pDummyCrow->m_sBasic.m_sResist.nSpirit );
	SetWin_Num_int ( this, IDC_EDIT_CROW_RESICE, m_pDummyCrow->m_sBasic.m_sResist.nIce );
	SetWin_Num_int ( this, IDC_EDIT_CROW_RESPOI, m_pDummyCrow->m_sBasic.m_sResist.nPoison );

	//Option
//	SetWin_Check ( this, IDC_CHECK_CROW_BOSS, m_pDummyCrow->IsBoss() );
//	SetWin_Check ( this, IDC_CHECK_CROW_IGNORESHOCK, m_pDummyCrow->IsIgnoreShock() );
	SetWin_Check ( this, IDC_CHECK_CROW_BARRIER, m_pDummyCrow->IsBarrier() );
	SetWin_Check ( this, IDC_CHECK_CROW_CDCERTIFY, m_pDummyCrow->IsCdCertify() );
	SetWin_Check ( this, IDC_CHECK_CROW_POSHOLD, m_pDummyCrow->IsPosHold() );
	SetWin_Check ( this, IDC_CHECK_CROW_DIRHOLD, m_pDummyCrow->IsDirHold() );
//	SetWin_Check ( this, IDC_CHECK_CROW_AUTODROP, m_pDummyCrow->IsAutoDrop() );
	SetWin_Num_float ( this, IDC_EDIT_CROW_LIVETIME, m_pDummyCrow->m_sAction.m_fLiveTime );
	SetWin_Check ( this, IDC_CHECK_CROW_BUSUNIT, m_pDummyCrow->IsBusUnit() );
	SetWin_Check ( this, IDC_CHECK_CROW_INVIS, m_pDummyCrow->IsInVisible() );
	SetWin_Check ( this, IDC_CHECK_CROW_RECVIS, m_pDummyCrow->IsRecVisible() );
	SetWin_Check ( this, IDC_CHECK_CROW_TARSHORT, m_pDummyCrow->IsTarShort() );

//	SetWin_Check ( this, IDC_CHECK_EMCROWACT_SG, m_pDummyCrow->m_sAction.dwMobReqSchool&GLSCHOOL_00  );
//	SetWin_Check ( this, IDC_CHECK_EMCROWACT_MP, m_pDummyCrow->m_sAction.dwMobReqSchool&GLSCHOOL_01  );
//	SetWin_Check ( this, IDC_CHECK_EMCROWACT_PHX, m_pDummyCrow->m_sAction.dwMobReqSchool&GLSCHOOL_02  );
//	SetWin_Num_int ( this, IDC_EDIT_SCHOOLREQ, m_pDummyCrow->m_sAction.dwMobReqSchool );

//	SetWin_Check ( this, IDC_CHECK_CROW_KNOCK, m_pDummyCrow->IsKnock() );

	//Movement and itemgen
	SetWin_Combo_Sel ( this, IDC_COMBO_CROW_MOVETYPE, COMMENT::MOVETYPE[m_pDummyCrow->m_sAction.m_emMoveType] );
	SetWin_Num_float ( this, IDC_EDIT_CROW_FHEIGHT, m_pDummyCrow->m_sAction.m_fDriftHeight );
	SetWin_Num_float ( this, IDC_EDIT_CROW_WALK, m_pDummyCrow->m_sAction.m_fWalkVelo );
	SetWin_Num_float ( this, IDC_EDIT_CROW_RUN, m_pDummyCrow->m_sAction.m_fRunVelo );
	SetWin_Check ( this, IDC_CHECK_CROW_RUN, m_pDummyCrow->m_sAction.m_bRun );
	SetWin_Num_int ( this, IDC_EDIT_CROW_BONUSEXP, m_pDummyCrow->m_sBasic.m_wBonusExp );
	SetWin_Num_int ( this, IDC_EDIT_CROW_GENMONEY, m_pDummyCrow->m_sGenerate.m_dwGenMoney );
	SetWin_Num_int ( this, IDC_EDIT_CROW_GENMONRATE, m_pDummyCrow->m_sGenerate.m_wGenMoney_Rate );
	SetWin_Num_int ( this, IDC_EDIT_CROW_GENITEMMID, m_pDummyCrow->m_sGenerate.m_sGenItemID.wMainID );
	SetWin_Num_int ( this, IDC_EDIT_CROW_GENITEMSID, m_pDummyCrow->m_sGenerate.m_sGenItemID.wSubID );
	SetWin_Num_int ( this, IDC_EDIT_CROW_GENITEMRATE, m_pDummyCrow->m_sGenerate.m_wGenItem_Rate );

	//Glogicserver file
	SetWin_Text ( this, IDC_EDIT_CROW_ITEMFILE, m_pDummyCrow->m_sGenerate.m_strGenItem.c_str() );
	SetWin_Text ( this, IDC_EDIT_CROW_QBOXFILE, m_pDummyCrow->m_sGenerate.m_strQtGenItem.c_str() );

	//Monster Act
	//SetWin_Combo_Sel ( this, IDC_COMBO_CROW_ACTUP, COMMENT::szCROWACT_UP[m_pDummyCrow->m_sAction.m_emActionUP] );
	//SetWin_Combo_Sel ( this, IDC_COMBO_CROW_ACTDN, COMMENT::szCROWACT_DN[m_pDummyCrow->m_sAction.m_emActionDN] );
	SetWin_Num_float ( this, IDC_EDIT_CROW_ACTDNRATE, m_pDummyCrow->m_sAction.m_fActionDNRate );
	SetWin_Check ( this, IDC_CHECK_CROW_MOBLINK, m_pDummyCrow->m_sAction.m_bMobLink );
	SetWin_Num_int ( this, IDC_EDIT_CROW_MOBMID, m_pDummyCrow->m_sAction.m_sMobLinkID.wMainID );
	SetWin_Num_int ( this, IDC_EDIT_CROW_MOBSID, m_pDummyCrow->m_sAction.m_sMobLinkID.wSubID );
	SetWin_Num_float ( this, IDC_EDIT_CROW_MOBSCALE, m_pDummyCrow->m_sAction.m_fMobLinkScale );
	SetWin_Num_float ( this, IDC_EDIT_CROW_MOBDELAY, m_pDummyCrow->m_sAction.m_fMobLinkDelay );
	SetWin_Num_int ( this, IDC_EDIT_CROW_BODYRAD, m_pDummyCrow->m_sAction.m_wBodyRadius );
	SetWin_Text ( this, IDC_EDIT_CROW_SKINFILE, m_pDummyCrow->GetSkinObjFile() );
	SetWin_Text ( this, IDC_EDIT_CROW_TALKFILE, m_pDummyCrow->GetTalkFile() );

	//Sale file
	SetWin_Text ( this, IDC_EDIT_CROW_SALEFILE1, m_pDummyCrow->m_sAction.m_strSaleFile[0].c_str() );
	SetWin_Text ( this, IDC_EDIT_CROW_SALEFILE2, m_pDummyCrow->m_sAction.m_strSaleFile[1].c_str() );
	SetWin_Text ( this, IDC_EDIT_CROW_SALEFILE3, m_pDummyCrow->m_sAction.m_strSaleFile[2].c_str() );

	//Effect
	SetWin_Text ( this, IDC_EDIT_CROW_BIRTHEFF, m_pDummyCrow->m_sAction.m_strBirthEffect.c_str() );
	SetWin_Text ( this, IDC_EDIT_CROW_KILLEFF, m_pDummyCrow->m_sAction.m_strFallingEffect.c_str() );
	SetWin_Text ( this, IDC_EDIT_CROW_BLOWEFF, m_pDummyCrow->m_sAction.m_strBlowEffect.c_str() );
	SetWin_Check ( this, IDC_CHECK_CROW_AFTERFALL, m_pDummyCrow->m_sAction.m_bAfterFall_NoBody );

	OnBnClickedCheckCrowMoblink();

}

BOOL CCrowData::InverseUpdateCrows ()
{
	//strNameTemp = m_pDummyCrow->m_sBasic.m_szName;

	m_pDummyCrow->m_sBasic.sNativeID.wMainID = GetWin_Num_int ( this, IDC_EDIT_CROW_MID );
	m_pDummyCrow->m_sBasic.sNativeID.wSubID = GetWin_Num_int ( this, IDC_EDIT_CROW_SID );

	/*strNameTemp = GetWin_Text ( this, IDC_EDIT_CROW_NAMECODE ).GetString();
	strKeyName = GetWin_Text ( this, IDC_EDIT_CROW_NAMECODE ).GetString();
	m_pDummyCrow->GetName() = GetWin_Text ( this, IDC_EDIT_CROW_NAME ).GetString();
	strName = GetWin_Text ( this, IDC_EDIT_CROW_NAME ).GetString();*/

	m_pDummyCrow->m_sBasic.m_emTribe = (EMTRIBE) GetWin_Combo_Sel ( this, IDC_COMBO_CROW_TRIBE );
	m_pDummyCrow->m_sBasic.m_emCrow = (EMCROW) GetWin_Combo_Sel ( this, IDC_COMBO_CROW_TYPE );
	m_pDummyCrow->m_sBasic.m_emBright = (EMBRIGHT) GetWin_Combo_Sel ( this, IDC_COMBO_CROW_BRIGHT );
	m_pDummyCrow->m_sBasic.m_emPetType = (PETTYPE) GetWin_Combo_Sel ( this, IDC_COMBO_CROW_PETTYPE );

	//HP+MP+SP
	m_pDummyCrow->m_sBasic.m_wLevel = GetWin_Num_int ( this, IDC_EDIT_CROW_LEVEL );
	m_pDummyCrow->m_sBasic.m_dwHP = (DWORD)GetWin_Num_int ( this, IDC_EDIT_CROW_HP );
	m_pDummyCrow->m_sBasic.m_wMP = GetWin_Num_int ( this, IDC_EDIT_CROW_MP );
	m_pDummyCrow->m_sBasic.m_wSP = GetWin_Num_int ( this, IDC_EDIT_CROW_SP );

	//HP+MP+SP Recovery & Gen Time crow
	m_pDummyCrow->m_sBasic.m_dwGenTime = GetWin_Num_int ( this, IDC_EDIT_CROW_GENTIME );
	m_pDummyCrow->m_sBasic.m_fIncHP = GetWin_Num_float ( this, IDC_EDIT_CROW_HPREC );
	m_pDummyCrow->m_sBasic.m_fIncMP = GetWin_Num_float ( this, IDC_EDIT_CROW_MPREC );
	m_pDummyCrow->m_sBasic.m_fIncSP = GetWin_Num_float ( this, IDC_EDIT_CROW_SPREC );

	//Attack & Defense
	m_pDummyCrow->m_sBasic.m_wAvoidRate = GetWin_Num_int ( this, IDC_EDIT_CROW_AVOID );
	m_pDummyCrow->m_sBasic.m_wViewRange = GetWin_Num_int ( this, IDC_EDIT_CROW_VIEWRANGE );
	m_pDummyCrow->m_sBasic.m_wHitRate = GetWin_Num_int ( this, IDC_EDIT_CROW_HIT );
	m_pDummyCrow->m_sBasic.m_wDefense = GetWin_Num_int ( this, IDC_EDIT_CROW_DEF );

	//Resist
	m_pDummyCrow->m_sBasic.m_sResist.nFire = GetWin_Num_int ( this, IDC_EDIT_CROW_RESFIRE );
	m_pDummyCrow->m_sBasic.m_sResist.nElectric = GetWin_Num_int ( this, IDC_EDIT_CROW_RESELE );
	m_pDummyCrow->m_sBasic.m_sResist.nSpirit = GetWin_Num_int ( this, IDC_EDIT_CROW_RESSPI );
	m_pDummyCrow->m_sBasic.m_sResist.nIce = GetWin_Num_int ( this, IDC_EDIT_CROW_RESICE );
	m_pDummyCrow->m_sBasic.m_sResist.nPoison = GetWin_Num_int ( this, IDC_EDIT_CROW_RESPOI );

	//Option
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_BOSS ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_BOSS );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_IGNORESHOCK ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_IGNORE_SHOCK );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_BARRIER ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_BARRIER );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_CDCERTIFY ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_CDCERTIFY );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_POSHOLD ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_POSHOLD );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_DIRHOLD ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_DIRHOLD );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_AUTODROP ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_AUTODROP );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_BUSUNIT ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_BUSUNIT );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_INVIS ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_INVISIBLE );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_RECVIS ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_RECVISIBLE );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_TARSHORT ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_TARSHORT );
	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_CROW_KNOCK ), m_pDummyCrow->m_sAction.m_dwActFlag, EMCROWACT_KNOCK );
	
//	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_EMCROWACT_SG ), m_pDummyCrow->m_sAction.dwMobReqSchool,GLSCHOOL_00  );
//	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_EMCROWACT_MP ), m_pDummyCrow->m_sAction.dwMobReqSchool,GLSCHOOL_01  );
//	SetCheck_Flags ( GetWin_Check ( this, IDC_CHECK_EMCROWACT_PHX ), m_pDummyCrow->m_sAction.dwMobReqSchool,GLSCHOOL_02  );
	m_pDummyCrow->m_sAction.m_fLiveTime = GetWin_Num_float ( this, IDC_EDIT_CROW_LIVETIME );

	//Movement and itemgen
	m_pDummyCrow->m_sAction.m_emMoveType = (EMMOVETYPE) GetWin_Combo_Sel ( this, IDC_COMBO_CROW_MOVETYPE );
	m_pDummyCrow->m_sAction.m_fDriftHeight = GetWin_Num_float ( this, IDC_EDIT_CROW_FHEIGHT );
	m_pDummyCrow->m_sAction.m_fWalkVelo = GetWin_Num_float ( this, IDC_EDIT_CROW_WALK );
	m_pDummyCrow->m_sAction.m_fRunVelo = GetWin_Num_float ( this, IDC_EDIT_CROW_RUN );
	m_pDummyCrow->m_sBasic.m_wBonusExp = GetWin_Num_int ( this, IDC_EDIT_CROW_BONUSEXP );
	m_pDummyCrow->m_sGenerate.m_dwGenMoney = GetWin_Num_int ( this, IDC_EDIT_CROW_GENMONEY );
	m_pDummyCrow->m_sGenerate.m_wGenMoney_Rate = GetWin_Num_int ( this, IDC_EDIT_CROW_GENMONRATE );
	m_pDummyCrow->m_sGenerate.m_sGenItemID.wMainID = GetWin_Num_int ( this, IDC_EDIT_CROW_GENITEMMID );
	m_pDummyCrow->m_sGenerate.m_sGenItemID.wSubID = GetWin_Num_int ( this, IDC_EDIT_CROW_GENITEMSID );
	m_pDummyCrow->m_sGenerate.m_wGenItem_Rate = GetWin_Num_int ( this, IDC_EDIT_CROW_GENITEMRATE );
	m_pDummyCrow->m_sAction.m_bRun = GetWin_Check ( this, IDC_CHECK_CROW_RUN );

	//Glogicserver file
	m_pDummyCrow->m_sGenerate.m_strGenItem = GetWin_Text ( this, IDC_EDIT_CROW_ITEMFILE ).GetString();
	m_pDummyCrow->m_sGenerate.m_strQtGenItem = GetWin_Text ( this, IDC_EDIT_CROW_QBOXFILE ).GetString();

	//Monster Act
	//m_pDummyCrow->m_sAction.m_emActionUP = (EMCROWACT_UP) GetWin_Combo_Sel ( this, IDC_COMBO_CROW_ACTUP );
	//m_pDummyCrow->m_sAction.m_emActionDN = (EMCROWACT_DN) GetWin_Combo_Sel ( this, IDC_COMBO_CROW_ACTDN );
	m_pDummyCrow->m_sAction.m_fActionDNRate = GetWin_Num_float ( this, IDC_EDIT_CROW_ACTDNRATE );
	m_pDummyCrow->m_sAction.m_bMobLink = GetWin_Check ( this, IDC_CHECK_CROW_MOBLINK );
	m_pDummyCrow->m_sAction.m_sMobLinkID.wMainID = GetWin_Num_int ( this, IDC_EDIT_CROW_MOBMID );
	m_pDummyCrow->m_sAction.m_sMobLinkID.wSubID = GetWin_Num_int ( this, IDC_EDIT_CROW_MOBSID );
	m_pDummyCrow->m_sAction.m_fMobLinkScale = GetWin_Num_float ( this, IDC_EDIT_CROW_MOBSCALE );
	m_pDummyCrow->m_sAction.m_fMobLinkDelay = GetWin_Num_float ( this, IDC_EDIT_CROW_MOBDELAY );
	m_pDummyCrow->m_sAction.m_wBodyRadius = GetWin_Num_int ( this, IDC_EDIT_CROW_BODYRAD );
	m_pDummyCrow->m_sAction.m_strSkinObj = GetWin_Text ( this, IDC_EDIT_CROW_SKINFILE ).GetString();
	m_pDummyCrow->m_sAction.m_strTalkFile = GetWin_Text ( this, IDC_EDIT_CROW_TALKFILE ).GetString();

	//Sale file
	m_pDummyCrow->m_sAction.m_strSaleFile[0] = GetWin_Text ( this, IDC_EDIT_CROW_SALEFILE1 ).GetString();
	m_pDummyCrow->m_sAction.m_strSaleFile[1] = GetWin_Text ( this, IDC_EDIT_CROW_SALEFILE2 ).GetString();
	m_pDummyCrow->m_sAction.m_strSaleFile[2] = GetWin_Text ( this, IDC_EDIT_CROW_SALEFILE3 ).GetString();

	//Effect
	m_pDummyCrow->m_sAction.m_strBirthEffect = GetWin_Text ( this, IDC_EDIT_CROW_BIRTHEFF ).GetString();
	m_pDummyCrow->m_sAction.m_strFallingEffect = GetWin_Text ( this, IDC_EDIT_CROW_KILLEFF ).GetString();
	m_pDummyCrow->m_sAction.m_strBlowEffect = GetWin_Text ( this, IDC_EDIT_CROW_BLOWEFF ).GetString();
	m_pDummyCrow->m_sAction.m_bAfterFall_NoBody = GetWin_Check ( this, IDC_CHECK_CROW_AFTERFALL );

	return TRUE;
}


void CCrowData::OnBnClickedButtonNext()
{
	// TODO: Add your control notification handler code here
	if ( !InverseUpdateCrows() )
	{
		return;
	}

	SCROWDATA* sCrowNode;
	sCrowNode = m_pDummyCrow;

	GLCrowDataMan::GetInstance().InsertCrowData ( m_pDummyCrow->m_sBasic.sNativeID, sCrowNode );

	CString strTemp("");
	strTemp = GetWin_Text ( this, IDC_EDIT_CROW_NAME ).GetString();
	std::string szKey( m_pDummyCrow->m_sBasic.m_szName ), szName( strTemp );
	//GLStringTable::GetInstance().InsertString ( strKeyName, strName, GLStringTable::CROW );
	GLStringTable::GetInstance().InsertString ( szKey, szName, GLStringTable::CROW );

	m_pSheetTab->ActiveCrowAttackPage ( m_CallPage, m_pCrow );
	m_pCrow = NULL;
}

void CCrowData::InitDefaultCtrls()
{
	GetDlgItem ( IDC_BUTTON_PREV )->EnableWindow ( FALSE );

	GetDlgItem ( IDC_EDIT_CROW_LIVETIME)->EnableWindow ( FALSE );

	SetWin_Combo_Init ( this, IDC_COMBO_CROW_TRIBE, COMMENT::TRIBE, TRIBE_NSIZE );
	SetWin_Combo_Init ( this, IDC_COMBO_CROW_TYPE, COMMENT::CROW, CROW_NUM );
	SetWin_Combo_Init ( this, IDC_COMBO_CROW_BRIGHT, COMMENT::BRIGHT, BRIGHT_SIZE );
	SetWin_Combo_Init ( this, IDC_COMBO_CROW_PETTYPE, COMMENT::PET_TYPE, PETTYPE_SIZE );

	SetWin_Combo_Init ( this, IDC_COMBO_CROW_MOVETYPE, COMMENT::MOVETYPE, MOVETYPE_NSIZE );

	//SetWin_Combo_Init ( this, IDC_COMBO_CROW_ACTUP, COMMENT::szCROWACT_UP, EMCROWACT_UP_NSIZE );
	//SetWin_Combo_Init ( this, IDC_COMBO_CROW_ACTDN, COMMENT::szCROWACT_DN, EMCROWACT_DN_NSIZE );
}


void CCrowData::OnBnClickedButtonCrowItemfile()
{
	// TODO: Add your control notification handler code here
	CString szFilter = "Gen Item File (*.genitem)|*.genitem|";

	CFileDialog dlg(TRUE,".genitem",NULL,OFN_HIDEREADONLY|OFN_OVERWRITEPROMPT, szFilter,
		(CCrowData*)this);

	dlg.m_ofn.lpstrInitialDir = GLOGIC::GetServerPath();
	if ( dlg.DoModal() == IDOK )
	{
		SetWin_Text ( this, IDC_EDIT_CROW_ITEMFILE, dlg.GetFileName().GetString() );
	}
}

void CCrowData::OnBnClickedButtonCrowQboxfile()
{
	// TODO: Add your control notification handler code here
	CString szFilter = "Gen Item File (*.genitem)|*.genitem|";

	CFileDialog dlg(TRUE,".genitem",NULL,OFN_HIDEREADONLY|OFN_OVERWRITEPROMPT, szFilter,
		(CCrowData*)this);

	dlg.m_ofn.lpstrInitialDir = GLOGIC::GetServerPath();
	if ( dlg.DoModal() == IDOK )
	{
		SetWin_Text ( this, IDC_EDIT_CROW_QBOXFILE, dlg.GetFileName().GetString() );
	}
}

void CCrowData::OnBnClickedButtonCrowSkinfile()
{
	// TODO: Add your control notification handler code here
	CString szFilter = "SkinObject File (*.chf)|*.chf|";

	CFileDialog dlg(TRUE,".chf",NULL,OFN_HIDEREADONLY|OFN_OVERWRITEPROMPT, szFilter,
		(CCrowData*)this);

	dlg.m_ofn.lpstrInitialDir = DxSkinCharDataContainer::GetInstance().GetPath();
	if ( dlg.DoModal() == IDOK )
	{
		SetWin_Text ( this, IDC_EDIT_CROW_SKINFILE, dlg.GetFileName().GetString() );
	}
}

void CCrowData::OnBnClickedButtonCrowTalkfile()
{
	// TODO: Add your control notification handler code here
	CString szFilter = "Conversation File (*.ntk)|*.ntk|";

	CFileDialog dlg(TRUE,".ntk",NULL,OFN_HIDEREADONLY|OFN_OVERWRITEPROMPT, szFilter,
		(CCrowData*)this);

	dlg.m_ofn.lpstrInitialDir = CNpcDialogueSet::GetPath();
	if ( dlg.DoModal() == IDOK )
	{
		SetWin_Text ( this, IDC_EDIT_CROW_TALKFILE, dlg.GetFileName().GetString() );
	}
}

void CCrowData::LoadSaleFile ( int nID )
{
	CString szFilter = "Crow Sale File (*.crowsale)|*.crowsale|";

	CFileDialog dlg(TRUE,".crowsale",NULL,OFN_HIDEREADONLY|OFN_OVERWRITEPROMPT, szFilter,
		(CCrowData*)this);

	dlg.m_ofn.lpstrInitialDir = GLOGIC::GetPath();
	if ( dlg.DoModal() == IDOK )
	{
		SetWin_Text ( this, nID, dlg.GetFileName().GetString() );
	}
}

void CCrowData::OnBnClickedButtonCrowSalefile1()
{
	// TODO: Add your control notification handler code here
	LoadSaleFile ( IDC_EDIT_CROW_SALEFILE1 );
}

void CCrowData::OnBnClickedButtonCrowSalefile2()
{
	// TODO: Add your control notification handler code here
	LoadSaleFile ( IDC_EDIT_CROW_SALEFILE2 );
}

void CCrowData::OnBnClickedButtonCrowSalefile3()
{
	// TODO: Add your control notification handler code here
	LoadSaleFile ( IDC_EDIT_CROW_SALEFILE3 );
}

void CCrowData::LoadEffFile ( int nID )
{
	CString szFilter = "Effect File (*.egp)|*.egp|";

	CFileDialog dlg(TRUE,".egp",NULL,OFN_HIDEREADONLY|OFN_OVERWRITEPROMPT, szFilter,
		(CCrowData*)this);

	dlg.m_ofn.lpstrInitialDir = DxEffcharDataMan::GetInstance().GetPath();
	if ( dlg.DoModal() == IDOK )
	{
		SetWin_Text ( this, nID, dlg.GetFileName().GetString() );
	}
}

void CCrowData::OnBnClickedButtonCrowBirtheff()
{
	// TODO: Add your control notification handler code here
	LoadEffFile ( IDC_EDIT_CROW_BIRTHEFF );
}

void CCrowData::OnBnClickedButtonCrowKilleff()
{
	// TODO: Add your control notification handler code here
	LoadEffFile ( IDC_EDIT_CROW_KILLEFF );
}

void CCrowData::OnBnClickedButtonCrowBloweff()
{
	// TODO: Add your control notification handler code here
	LoadEffFile ( IDC_EDIT_CROW_BLOWEFF );
}

void CCrowData::SetReadMode()
{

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

void CCrowData::OnEnChangeEditCrowName()
{
	// TODO:  If this is a RICHEDIT control, the control will not
	// send this notification unless you override the CPropertyPage::OnInitDialog()
	// function and call CRichEditCtrl().SetEventMask()
	// with the ENM_CHANGE flag ORed into the mask.

	// TODO:  Add your control notification handler code here
	/*const char * szTemp =  GLStringTable::GetInstance().GetString( GetWin_Text( this, IDC_EDIT_CROW_NAMECODE ).GetString(), GLStringTable::CROW );
	if( szTemp )
	{
		SetWin_Text ( this, IDC_EDIT_CROW_NAME, szTemp );	
	}
	else
	{
		SetWin_Text ( this, IDC_EDIT_CROW_NAME, "" );
	}*/
}

void CCrowData::OnBnClickedCheckCrowMoblink()
{
	// TODO: Add your control notification handler code here
	BOOL bCheck( GetWin_Check ( this, IDC_CHECK_CROW_MOBLINK ) );
	if ( bCheck == FALSE )
	{
		GetDlgItem ( IDC_EDIT_CROW_MOBMID )->EnableWindow ( FALSE );
		GetDlgItem ( IDC_EDIT_CROW_MOBSID )->EnableWindow ( FALSE );
		GetDlgItem ( IDC_EDIT_CROW_MOBSCALE )->EnableWindow ( FALSE );
		GetDlgItem ( IDC_EDIT_CROW_MOBDELAY )->EnableWindow ( FALSE );
	}
	else
	{
		GetDlgItem ( IDC_EDIT_CROW_MOBMID )->EnableWindow ( TRUE );
		GetDlgItem ( IDC_EDIT_CROW_MOBSID )->EnableWindow ( TRUE );
		GetDlgItem ( IDC_EDIT_CROW_MOBSCALE )->EnableWindow ( TRUE );
		GetDlgItem ( IDC_EDIT_CROW_MOBDELAY )->EnableWindow ( TRUE );
	}
}

void CCrowData::OnBnClickedCheckCrowAutodrop()
{
	// TODO: Add your control notification handler code here
	BOOL bCheck ( GetWin_Check ( this, IDC_CHECK_CROW_AUTODROP ) );
	if ( bCheck == FALSE )
	{
		GetDlgItem ( IDC_EDIT_CROW_LIVETIME )->EnableWindow ( FALSE );
	}
	else
	{
		GetDlgItem ( IDC_EDIT_CROW_LIVETIME )->EnableWindow ( TRUE );
	}
}
