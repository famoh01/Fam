#pragma once
#include "GLCrowData.h"

// CCrowData dialog
class	CsheetWithTab;
struct	SCROWDATA;

class CCrowData : public CPropertyPage
{
	DECLARE_DYNAMIC(CCrowData)

public:
	CCrowData( LOGFONT logfont);
	virtual ~CCrowData();

// Dialog Data
	enum { IDD = IDD_CROWDATA_DIALOG };

protected:
	CsheetWithTab*	m_pSheetTab;
	int				m_CallPage;

	SCROWDATA*		m_pDummyCrow;
	SCROWDATA*		m_pCrow;

	BOOL			m_bDlgInit;

	std::string		strNameTemp;
	std::string		strKeyName;
	std::string		strName;
	CFont*			m_pFont;

public:
	void	SetCallPage ( int CallPage ) { m_CallPage = CallPage; }
	void	SetSheetTab ( CsheetWithTab* pSheetTab ) { m_pSheetTab = pSheetTab; }
	BOOL	SetCrow ( SCROWDATA* pCrow );

protected:
	void	UpdateCrows ();
	BOOL	InverseUpdateCrows ();
	void	InitDefaultCtrls ();
	void	LoadSaleFile( int nID );
	void	LoadEffFile ( int nID );

	//////////////////////////////////////////////////////////////////////////////
	//	¸®ÆÑÅä¸µ Àû¿ëÆã¼Ç
public:
	void	InitAllCrow ();
	void	SetReadMode ();

protected:
	virtual void DoDataExchange(CDataExchange* pDX);    // DDX/DDV support

	DECLARE_MESSAGE_MAP()


public:
	afx_msg void OnBnClickedButtonCancel();
	afx_msg void OnBnClickedButtonOk();
	afx_msg void OnBnClickedButtonNext();
	afx_msg void OnBnClickedButtonCrowItemfile();
	afx_msg void OnBnClickedButtonCrowQboxfile();
	afx_msg void OnBnClickedButtonCrowSkinfile();
	afx_msg void OnBnClickedButtonCrowTalkfile();
	afx_msg void OnBnClickedButtonCrowSalefile1();
	afx_msg void OnBnClickedButtonCrowSalefile2();
	afx_msg void OnBnClickedButtonCrowSalefile3();
	afx_msg void OnBnClickedButtonCrowBirtheff();
	afx_msg void OnBnClickedButtonCrowKilleff();
	afx_msg void OnBnClickedButtonCrowBloweff();
	afx_msg void OnEnChangeEditCrowName();
	virtual BOOL OnInitDialog();
	afx_msg void OnBnClickedCheckCrowMoblink();
	afx_msg void OnBnClickedCheckCrowAutodrop();
};
