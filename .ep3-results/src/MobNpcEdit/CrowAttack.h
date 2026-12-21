#pragma once
#include "afxwin.h"
#include "GLCrowData.h"
#include "afxcmn.h"


// CCrowAttack dialog
class	CsheetWithTab;
struct	SCROWDATA;

enum EMCROWATTPAGE
{
	EMCROWATTFIRST		= 0,
	EMCROWATTSECOND		= 1,
	EMCROWATTTHIRT		= 2,
//	EMCROWATTFOURTH		= 3,
//	EMCROWATTFIFTH		= 4,
	EMCROWATTPAGE_SIZE	= 3
};

enum EMCROWSKILLTAR
{
	CROWTAR_OUR	= 0,
	CROWTAR_ENEMY	= 1,

	CROWSKTAR_SIZE	= 2
};

extern std::string strCrowAttPage[EMCROWATTPAGE_SIZE];
//extern std::string strCrowSkillTar[CROWSKTAR_SIZE];

class CCrowAttack : public CPropertyPage
{
	DECLARE_DYNAMIC(CCrowAttack)

public:
	CCrowAttack( LOGFONT logfont );
	virtual ~CCrowAttack();

// Dialog Data
	enum { IDD = IDD_CROWATTACK_DIALOG };

protected:
	CsheetWithTab*	m_pSheetTab;
	int				m_CallPage;

	SCROWDATA*		m_pDummyCrow;
	SCROWDATA*		m_pCrow;

	BOOL			m_bDlgInit;
	CFont*			m_pFont;
	int				m_nAttPage;

public:
	void	SetCallPage ( int CallPage ) { m_CallPage = CallPage; }
	void	SetSheetTab ( CsheetWithTab* pSheetTab ) { m_pSheetTab = pSheetTab; }
	BOOL	SetCrow ( SCROWDATA* pCrow );
	void	InitAllCrow ();
	void	InitMobPattern ();
	void	SetReadMode();

protected:
	void	UpdateCrows ( int nAttPage );
	bool	InverseUpdateCrows ( int nAttPage );
	void	InitDefaultCtrls ();
	void	LoadBodyEffFile ( int nID );

protected:
	virtual void DoDataExchange(CDataExchange* pDX);    // DDX/DDV support

	DECLARE_MESSAGE_MAP()

public:
	afx_msg void OnBnClickedButtonCancel();
	afx_msg void OnBnClickedButtonOk();
	afx_msg void OnBnClickedButtonPrev();
	afx_msg void OnCbnSelchangeComboAttBlowtype();
	afx_msg void OnBnClickedButtonSelfbodyFile();
	afx_msg void OnBnClickedButtonTarbodyFile();
	afx_msg void OnBnClickedButtonTaroriFile();
	afx_msg void OnBnClickedButtonAttPrev();
	afx_msg void OnBnClickedButtonAttNext();
	virtual BOOL OnInitDialog();
	CListCtrl m_list_Pattern;
	afx_msg void OnBnClickedButton1();
	afx_msg void OnBnClickedButtonPatternEdit();
	afx_msg void OnBnClickedButtonPatternOk();
	afx_msg void OnNMDblclkListPattern(NMHDR *pNMHDR, LRESULT *pResult);
};
