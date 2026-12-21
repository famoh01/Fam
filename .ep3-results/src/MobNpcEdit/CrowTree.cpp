#include "stdafx.h"
#include "MobNpcEdit.h"
#include "SheetWithTab.h"
#include "CrowTree.h"
#include ".\crowtree.h"

#ifdef _DEBUG
#define new DEBUG_NEW
#endif

IMPLEMENT_DYNAMIC(CCrowTree, CPropertyPage)
CCrowTree::CCrowTree( LOGFONT logfont )
	: CPropertyPage(CCrowTree::IDD),
	m_pFont( NULL )
{
	m_bDlgInit = FALSE;
	m_pDummyCrowNode = new SCROWDATA;	
	m_bDummyHasCrow = FALSE;

	m_pFont = new CFont();
	m_pFont->CreateFontIndirect(&logfont);
}

CCrowTree::~CCrowTree()
{
	SAFE_DELETE ( m_pDummyCrowNode );
	SAFE_DELETE ( m_pFont );
}

void CCrowTree::DoDataExchange(CDataExchange* pDX)
{
	CPropertyPage::DoDataExchange(pDX);
	DDX_Control(pDX, IDC_TREE_CROW, m_ctrlCrowTree);
}

BEGIN_MESSAGE_MAP(CCrowTree, CPropertyPage)
	ON_NOTIFY(NM_RCLICK, IDC_TREE_CROW, OnNMRclickTreeCrow)
	ON_NOTIFY(NM_CLICK, IDC_TREE_CROW, OnNMClickTreeCrow)
	ON_NOTIFY(NM_DBLCLK, IDC_TREE_CROW, OnNMDblclkTreeCrow)
END_MESSAGE_MAP()

BOOL CCrowTree::OnInitDialog()
{
	CPropertyPage::OnInitDialog();

	m_pSheetTab->ChangeDialogFont( this, m_pFont, CDF_TOPLEFT );

	// TODO:  여기에 추가 초기화 작업을 추가합니다.
	m_bDlgInit = TRUE;
	UpdateTree ();

	return TRUE;  // return TRUE unless you set the focus to a control
	// 예외: OCX 속성 페이지는 FALSE를 반환해야 합니다.
}
void CCrowTree::OnNMRclickTreeCrow(NMHDR *pNMHDR, LRESULT *pResult)
{
	// TODO: Add your control notification handler code here
	*pResult = 0;

	POINT OriginPoint;
	GetCursorPos ( &OriginPoint );

	//	우클릭 강제 설정
	ForceSelectOnRightClick ( OriginPoint );

	//	메뉴 선택 & 선택 메뉴 실행
	RunSelectMenu ( GetSelectMenu ( OriginPoint ) );
}

void CCrowTree::OnNMClickTreeCrow(NMHDR *pNMHDR, LRESULT *pResult)
{
	// TODO: Add your control notification handler code here
	*pResult = 0;
}

void CCrowTree::RunSelectMenu ( int nSelect )
{
	HTREEITEM hCrow = m_ctrlCrowTree.GetSelectedItem ();

	PCROWDATA pCrowNode = NULL;
	if ( hCrow )
	{
		pCrowNode = (PCROWDATA)m_ctrlCrowTree.GetItemData ( hCrow );
	}

	switch ( nSelect )
	{
	case ID_CROWDATA_CROWDATAEDIT:
		{
			if ( GetSelectCrow () )
			{				
				m_pSheetTab->ActiveCrowDataPage ( CROWTREE_PAGE, pCrowNode );
			}			
		}
		break;
	case ID_CROWDATA_CROWATTACKEDIT:
		{
			if ( GetSelectCrow () )
			{
				m_pSheetTab->ActiveCrowAttackPage ( CROWTREE_PAGE, pCrowNode );
			}			
		}
		break;
	case ID_CROWDATA_ADD:
		{
			AddCrow ();
		}
		break;
	case ID_CROWDATA_DEL:
		{
			if ( GetSelectCrow () )
			{
				if ( MessageBox ( "Do you want to delete?", "Question", MB_YESNO ) == IDYES )
				{
					DelCrow();
				}
			}
		}
		break;
	case ID_CROWDATA_COPY:
		{
			CopyCrow ();
		}
		break;
	case ID_CROWDATA_PASTE_NEW:
		{
			PasteCrowNew ();
		}
		break;
	case ID_CROWDATA_PASTE_VALUE:
		{
			PasteCrowValue ();
		}
		break;
	};
}

int CCrowTree::GetSelectMenu ( POINT pt )
{
	int pMenuID = 0;
	CMenu Menu;

	int SelectionMade = -1;

	VERIFY ( Menu.LoadMenu ( IDR_MENU_CROWDATA_POPUP ) );

		CMenu* pPopup = Menu.GetSubMenu ( pMenuID );
		ASSERT ( pPopup != NULL );	

		SetReadMode( pPopup );

		SelectionMade = pPopup->TrackPopupMenu (
			TPM_LEFTALIGN | TPM_LEFTBUTTON | TPM_NONOTIFY | TPM_RETURNCMD,
			pt.x, pt.y, this );

		pPopup->DestroyMenu ();

	return SelectionMade;
}

BOOL CCrowTree::UpdateTree ()
{
	if ( !m_bDlgInit )
	{
		return FALSE;
	}

	CleanAllCrow();

	for ( int MID = 0; MID < GLCrowDataMan::MAX_CROW_MID; MID++ )
	{
		HTREEITEM hMainCrow	= NULL;
		HTREEITEM hSubCrow	= NULL;

		for ( int SID = 0; SID < GLCrowDataMan::MAX_CROW_SID; SID++ )
		{
			PCROWDATA pCrow = GLCrowDataMan::GetInstance().GetCrowData ( MID, SID );

			if ( pCrow )
			{
				CString strCrow = GetFormatName ( pCrow );

				if ( !hMainCrow )
				{
					hMainCrow = m_ctrlCrowTree.InsertItem ( strCrow, m_TreeRoot );
					m_ctrlCrowTree.SetItemData ( hMainCrow, (DWORD_PTR)pCrow );

					m_TreeCrowList[MID][SID] = hMainCrow;
				}
				else
				{
					hSubCrow = m_ctrlCrowTree.InsertItem ( strCrow, hMainCrow );
					m_ctrlCrowTree.SetItemData ( hSubCrow, (DWORD_PTR)pCrow );

					m_TreeCrowList[MID][SID] = hSubCrow;
				}
			}
		}
	}
	return TRUE;
}

void CCrowTree::CleanAllCrow ()
{
	if ( !m_bDlgInit )
	{
		return ;
	}

	m_ctrlCrowTree.DeleteAllItems ();
	m_TreeRoot = m_ctrlCrowTree.InsertItem ( "Root Node" );
}

BOOL CCrowTree::CopyCrow ()
{
	HTREEITEM hMainCrow = m_ctrlCrowTree.GetSelectedItem ();
	if ( hMainCrow && hMainCrow != m_TreeRoot )
	{
		m_pDummyCrowNode = ((PCROWDATA)m_ctrlCrowTree.GetItemData ( hMainCrow ));
		m_bDummyHasCrow = TRUE;
		return TRUE;
	}

	return FALSE;
}

BOOL CCrowTree::PasteCrowNew ()
{
	if ( !m_bDummyHasCrow )
	{
		return FALSE;
	}

	HTREEITEM hMainCrow = m_ctrlCrowTree.GetSelectedItem ();
	if ( hMainCrow && GetSelectCrow () )	//	서브로 추가시
	{
		WORD MID = GetSelectCrow()->m_sBasic.sNativeID.wMainID;
		WORD SID = GLCrowDataMan::GetInstance().FindFreeCrowDataSID ( MID );
		if ( SID == ITEMID_NOTFOUND )
		{
			return FALSE;
		}

		SCROWDATA* sCrowNode;
		sCrowNode = m_pDummyCrowNode;
		sCrowNode->m_sBasic.sNativeID.wMainID = MID;
		sCrowNode->m_sBasic.sNativeID.wMainID = SID;

		GLCrowDataMan::GetInstance().InsertCrowData ( MID, SID, sCrowNode );
		PCROWDATA pCrowData = GLCrowDataMan::GetInstance().GetCrowData ( MID, SID );

		HTREEITEM hParentItem = m_ctrlCrowTree.GetParentItem ( hMainCrow );
		if ( hParentItem != m_TreeRoot )
		{
			UpdateCrow ( pCrowData, hParentItem );
		}
		else
		{
			UpdateCrow ( pCrowData, hMainCrow );
		}

		return TRUE;
	}
	else	//	메인으로 추가시
	{
		WORD MID = GLCrowDataMan::GetInstance().FindFreeCrowDataMID ();
		if ( MID == ITEMID_NOTFOUND )
		{
			return FALSE;
		}
		WORD SID = GLCrowDataMan::GetInstance().FindFreeCrowDataSID ( MID );
		if ( SID == ITEMID_NOTFOUND )
		{
			return FALSE;
		}
		
		SCROWDATA* sCrowNode;
		sCrowNode = m_pDummyCrowNode;
		sCrowNode->m_sBasic.sNativeID.wMainID = MID;
		sCrowNode->m_sBasic.sNativeID.wMainID = SID;

		GLCrowDataMan::GetInstance().InsertCrowData ( MID, SID, sCrowNode );
		PCROWDATA pCrowData = GLCrowDataMan::GetInstance().GetCrowData ( MID, SID );

		UpdateCrow ( pCrowData, NULL );
		
		return TRUE;
	}
}

BOOL CCrowTree::PasteCrowValue ()
{
	if ( !m_bDummyHasCrow )
	{
		return FALSE;
	}

	HTREEITEM hMainCrow = m_ctrlCrowTree.GetSelectedItem ();
	if ( hMainCrow && GetSelectCrow () )
	{		
		WORD MID = GetSelectCrow()->m_sBasic.sNativeID.wMainID;
		WORD SID = GetSelectCrow()->m_sBasic.sNativeID.wSubID;

		//(GetSelectCrow()) = m_pDummyCrowNode;

		GetSelectCrow()->m_sBasic.sNativeID.wMainID= MID;
		GetSelectCrow()->m_sBasic.sNativeID.wSubID = SID;

		m_ctrlCrowTree.SetItemText ( hMainCrow, GetFormatName ( GetSelectCrow() ) );
		
		return TRUE;
	}

	return FALSE;
}

BOOL CCrowTree::PreTranslateMessage ( MSG* pMsg )
{
	// TODO: 여기에 특수화된 코드를 추가 및/또는 기본 클래스를 호출합니다.
	switch ( pMsg->message )
	{
	case WM_KEYDOWN:
		{
			if ( pMsg->wParam == VK_RETURN )
			{
				HTREEITEM hCrow = m_ctrlCrowTree.GetSelectedItem ();
				if ( !hCrow ) return TRUE;

				PCROWDATA pCrowData = (PCROWDATA)m_ctrlCrowTree.GetItemData ( hCrow );
				if ( !pCrowData )
				{
					return TRUE;
				}

				m_pSheetTab->ActiveCrowDataPage ( CROWTREE_PAGE, pCrowData );
			}

			if ( ::GetKeyState ( VK_CONTROL ) < 0 )
			{
				if ( pMsg->wParam == 'C' )
				{
					RunSelectMenu ( ID_CROWDATA_COPY );
				}
			}

			if ( ::GetKeyState ( VK_CONTROL ) < 0 )
			{
				if ( pMsg->wParam == 'V' )
				{
					HTREEITEM hCrow = m_ctrlCrowTree.GetSelectedItem ();
					PCROWDATA pCrowData = (PCROWDATA)m_ctrlCrowTree.GetItemData ( hCrow );
					SetSelectCrow ( pCrowData );

					RunSelectMenu ( ID_CROWDATA_PASTE_NEW );
				}
			}

			if ( ::GetKeyState ( VK_CONTROL ) < 0 )
			{
				if ( pMsg->wParam == 'B' )
				{
					HTREEITEM hCrow = m_ctrlCrowTree.GetSelectedItem ();
					PCROWDATA pCrowData = (PCROWDATA)m_ctrlCrowTree.GetItemData ( hCrow );
					SetSelectCrow ( pCrowData );

					RunSelectMenu ( ID_CROWDATA_PASTE_VALUE );
				}
			}

		}
		break;
	}

	return CPropertyPage::PreTranslateMessage(pMsg);
}

void CCrowTree::SetSelectCrow ( PCROWDATA pCrowNode )
{
	m_pCrowNode = pCrowNode;
}

PCROWDATA CCrowTree::GetSelectCrow ()
{
	return m_pCrowNode;
}

void CCrowTree::SetReadMode ( CMenu* pMenu )
{
#ifdef READTOOL_PARAM

	pMenu->EnableMenuItem ( ID_CROWDATA_ADD, MF_BYCOMMAND | MF_DISABLED | MF_GRAYED );
	pMenu->EnableMenuItem ( ID_CROWDATA_DEL, MF_BYCOMMAND | MF_DISABLED | MF_GRAYED );
	pMenu->EnableMenuItem ( ID_CROWDATA_COPY, MF_BYCOMMAND | MF_DISABLED | MF_GRAYED );
	pMenu->EnableMenuItem ( ID_CROWDATA_PASTE_NEW, MF_BYCOMMAND | MF_DISABLED | MF_GRAYED );
	pMenu->EnableMenuItem ( ID_CROWDATA_PASTE_VALUE, MF_BYCOMMAND | MF_DISABLED | MF_GRAYED );

#endif
}
void CCrowTree::OnNMDblclkTreeCrow(NMHDR *pNMHDR, LRESULT *pResult)
{
	// TODO: Add your control notification handler code here
	//RunSelectMenu ( ID_CROWDATA_CROWDATAEDIT );
	*pResult = 0;

	HTREEITEM hCrow = m_ctrlCrowTree.GetSelectedItem ();

	PCROWDATA pCrowNode = (PCROWDATA)m_ctrlCrowTree.GetItemData ( hCrow );;
	m_pSheetTab->ActiveCrowDataPage ( m_CallPage, pCrowNode );

}
