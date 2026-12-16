USE [PTPLDB]
GO

/****** Object:  Table [dbo].[ModuleAccess]    Script Date: 11/12/2026 4:54:15 PM ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[ModuleAccess](
	[ID] [numeric](18, 0) IDENTITY(1,1) NOT NULL,
	[username] [varchar](100) NULL,
	[module] [varchar](50) NULL,
	[entry] [binary](1) NULL,
	[list] [binary](1) NULL,
	[alluser] [binary](1) NULL,
	[modidays] [numeric](3, 0) NULL,
 CONSTRAINT [PK_ModuleAccess] PRIMARY KEY CLUSTERED 
(
	[ID] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO

ALTER TABLE [dbo].[ModuleAccess] ADD  CONSTRAINT [DF_ModuleAccess_modidays]  DEFAULT ((1)) FOR [modidays]
GO

