#pragma once
#include "afxcmn.h"
#include "GLCrowData.h"

class	CsheetWithTab;
class CCrowTree : public CPropertyPage
{
	DECLARE_DYNAMIC(CCrowTree)

public:
	CCrowTree( LOGFONT logfont );
	virtual ~CCrowTree();

	enum { IDD = IDD_CROWTREE_DIALOG };

private:
	CsheetWithTab*	m_pSheetTab;
	BOOL			m_bDlgInit;
	HTREEITEM		m_TreeRoot;
	CFont*			m_pFont;
	HTREEITEM		m_TreeCrowList[GLCrowDataMan::MAX_CROW_MID][GLCrowDataMan::MAX_CROW_SID];	

public:
	BOOL	UpdateTree ();
	void	UpdateName ();
	//void	SetSelectIndex( int iSelectIndex );

private:
	BOOL	UpdateCrow ( PCROWDATA pCrowData, HTREEITEM hMainCrow );
	const char*	GetFormatName ( SCROWDATA* pCrowData );

public:
	void	SetSheetTab ( CsheetWithTab *pSheetTab ) { m_pSheetTab = pSheetTab; }
	void	CleanAllCrow ();
	void	SetReadMode( CMenu* pMenu );

private:
	PCROWDATA		m_pCrowNode;

	BOOL			m_bDummyHasCrow;
	PCROWDATA		m_pDummyCrowNode;

private:
	BOOL	AddCrow ();
	BOOL	AddCrowMain( HTREEITEM hMainCrow );
	BOOL	AddCrowSub ();    

	BOOL	DelCrow ();

	BOOL	CopyCrow ();
	BOOL	PasteCrowNew ();
	BOOL	PasteCrowValue ();

private:
	int		GetSelectMenu ( POINT pt );
	void	ForceSelectOnRightClick ( POINT pt );
	void	RunSelectMenu ( int nSelect );

	void		SetSelectCrow ( PCROWDATA pCrowNode );
	PCROWDATA	GetSelectCrow ();

protected:
	virtual void DoDataExchange(CDataExchange* pDX);    // DDX/DDV 지원입니다.

	DECLARE_MESSAGE_MAP()

public:
	CTreeCtrl m_ctrlCrowTree;
	afx_msg void OnNMRclickTreeCrow(NMHDR *pNMHDR, LRESULT *pResult);
	afx_msg void OnNMClickTreeCrow(NMHDR *pNMHDR, LRESULT *pResult);
	virtual BOOL PreTranslateMessage(MSG* pMsg);
	virtual BOOL OnInitDialog();
	afx_msg void OnNMDblclkTreeCrow(NMHDR *pNMHDR, LRESULT *pResult);

protected:
	int		m_CallPage;
};