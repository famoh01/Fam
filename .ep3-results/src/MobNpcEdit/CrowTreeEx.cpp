#include "stdafx.h"
#include "MobNpcEdit.h"
#include "SheetWithTab.h"
#include "CrowTree.h"
#include "GLStringTable.h"

#ifdef _DEBUG
#define new DEBUG_NEW
#endif

BOOL CCrowTree::UpdateCrow ( PCROWDATA pCrowData, HTREEITEM hMainCrow )
{
	CString strCrow;
	strCrow = GetFormatName ( pCrowData );

	if ( !hMainCrow )
	{
		hMainCrow = m_ctrlCrowTree.InsertItem ( strCrow, m_TreeRoot );
		m_ctrlCrowTree.SetItemData ( hMainCrow, (DWORD_PTR)pCrowData );
	}
	else
	{
		HTREEITEM hSubCrow = m_ctrlCrowTree.InsertItem ( strCrow, hMainCrow );
		m_ctrlCrowTree.SetItemData ( hSubCrow, (DWORD_PTR)pCrowData );
	}

	return TRUE;
}

BOOL CCrowTree::DelCrow ()
{
	if ( GetSelectCrow () )
	{
		WORD WID = GetSelectCrow()->m_sBasic.sNativeID.wMainID;
		WORD SID = GetSelectCrow()->m_sBasic.sNativeID.wSubID;

		if ( SID == 0 )	// 루트를 삭제하는 것이면...
		{
			for ( int i = 0; i < GLCrowDataMan::GetInstance().MAX_CROW_SID; i++ )
			{
				GLStringTable::GetInstance().DeleteString( WID, i, GLStringTable::CROW );
				GLCrowDataMan::GetInstance().DeleteCrowData ( WID, i );
			}
		}
		else
		{
			GLStringTable::GetInstance().DeleteString( GetSelectCrow()->m_sBasic.sNativeID.wMainID, GetSelectCrow()->m_sBasic.sNativeID.wSubID, GLStringTable::CROW );
			GLCrowDataMan::GetInstance().DeleteCrowData ( GetSelectCrow()->m_sBasic.sNativeID );
		}		
		
		m_ctrlCrowTree.DeleteItem ( m_ctrlCrowTree.GetSelectedItem () );

		return TRUE;	
	}

	return FALSE;
}

void CCrowTree::UpdateName ()
{
	HTREEITEM hCrow = m_ctrlCrowTree.GetSelectedItem ();
	GASSERT ( hCrow );
	PCROWDATA pCrowNode = (PCROWDATA)m_ctrlCrowTree.GetItemData ( hCrow );
	GASSERT ( pCrowNode );

	m_ctrlCrowTree.SetItemText ( hCrow, GetFormatName ( pCrowNode ) );
}

const char* CCrowTree::GetFormatName ( SCROWDATA* pCrowData )
{
	GASSERT ( pCrowData );

	static CString strCrow;
	strCrow.Format ( "[%04d/%02d] %s", pCrowData->m_sBasic.sNativeID.wMainID, pCrowData->m_sBasic.sNativeID.wSubID, pCrowData->GetName() );

	CString strNewName;
	std::string	strNameTemp = pCrowData->m_sBasic.m_szName;
	strNewName.Format( "CN_%03d_%03d", pCrowData->m_sBasic.sNativeID.wMainID, pCrowData->m_sBasic.sNativeID.wSubID );
	strNameTemp = strNewName;

	return strCrow.GetString();
}

BOOL CCrowTree::AddCrow()
{
	HTREEITEM hMainCrow = m_ctrlCrowTree.GetSelectedItem ();
	if ( hMainCrow && GetSelectCrow () )	//	서브로 추가시
	{		
		return AddCrowMain( hMainCrow );
	}
	else	//	메인으로 추가시
	{
		return AddCrowSub ();
	}
	
	return FALSE;
}

BOOL CCrowTree::AddCrowMain ( HTREEITEM hMainCrow )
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
	sCrowNode->m_sBasic.sNativeID.wSubID = SID;

	char szNewName[CHAR_SZNAME];
	std::string	strNameTemp = sCrowNode->m_sBasic.m_szName;
	sprintf ( szNewName, "CN_%03d_%03d", MID, SID );
	strNameTemp = szNewName;
	GLCrowDataMan::GetInstance().InsertCrowData ( MID, SID, sCrowNode );
	PCROWDATA pCROW = GLCrowDataMan::GetInstance().GetCrowData ( MID, SID );

    HTREEITEM hParentItem = m_ctrlCrowTree.GetParentItem ( hMainCrow );
	if ( hParentItem != m_TreeRoot )
	{
		UpdateCrow ( pCROW, hParentItem );
	}
	else
	{
		UpdateCrow ( pCROW, hMainCrow );
	}	

	return TRUE;
}

BOOL CCrowTree::AddCrowSub ()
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
	sCrowNode->m_sBasic.sNativeID.wSubID = SID;
	
	char szNewName[CHAR_SZNAME];
	std::string strNameTemp = sCrowNode->m_sBasic.m_szName;
	sprintf ( szNewName, "CN_%03d_%03d", MID, SID );
	strNameTemp = szNewName;
	GLCrowDataMan::GetInstance().InsertCrowData ( MID, SID, sCrowNode );
	PCROWDATA pCROW = GLCrowDataMan::GetInstance().GetCrowData ( MID, SID );

	UpdateCrow ( pCROW, NULL );

	return TRUE;
}

void CCrowTree::ForceSelectOnRightClick ( POINT pt )
{
	m_ctrlCrowTree.ScreenToClient( &pt );

	UINT uFlag = 0;
	PCROWDATA pCrowNode = NULL;
	HTREEITEM hItem = m_ctrlCrowTree.HitTest ( CPoint(pt), &uFlag );


    SetSelectCrow ( NULL );	
	if ( hItem )
	{
		m_ctrlCrowTree.SelectItem ( hItem );
		if ( uFlag & TVHT_ONITEMLABEL )
		{			
			SetSelectCrow ( (PCROWDATA)m_ctrlCrowTree.GetItemData ( hItem ) );
		}
	}
}